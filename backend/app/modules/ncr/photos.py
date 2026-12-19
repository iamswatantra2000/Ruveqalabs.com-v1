"""Photos in an 8D. Every upload is decoded and saved again as a plain JPEG: that proves it is a
picture, caps its size, and drops the location and camera data a phone writes into it."""

import io
import uuid
import warnings
from dataclasses import dataclass

import anyio
from PIL import Image, ImageOps

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.core.storage import ObjectMissing, ObjectStore
from app.modules.identity.service import Actor, context_of
from app.modules.ncr import repository
from app.modules.ncr.models import Ncr, NcrPhoto
from app.modules.ncr.service import NcrDetail, audit_ncr, get_detail, load_ncr

MAX_MB = 15
MAX_PER_NCR = 12
LONGEST_SIDE = 1600  # sharp at the width of an A4 page
MAX_PIXELS = 60_000_000  # a 48 MP phone photo fits; a decompression bomb doesn't
FORMATS = ("JPEG", "PNG", "WEBP")
FIX = "D6"  # the only section that can still get photos once the 8D is approved
WRITING = ("draft", "investigating", "contained", "drafting")

NOT_FOUND = AppError(404, "photo_not_found", "That photo doesn't exist or isn't in your plants.")
NOT_A_PHOTO = AppError(422, "not_a_photo", "We couldn't read this photo. Use a JPEG, PNG or WebP.")


@dataclass(frozen=True, slots=True)
class Picture:
    data: bytes
    width: int
    height: int


def clean(data: bytes) -> Picture:
    """The picture as an upright JPEG of at most LONGEST_SIDE, with no metadata."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", Image.DecompressionBombWarning)  # checked just below
            img: Image.Image = Image.open(io.BytesIO(data), formats=FORMATS)
        if img.width * img.height > MAX_PIXELS:
            raise AppError(
                422, "photo_too_big", "This photo has too many pixels. Use a smaller one."
            )
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info:
            img = img.convert("RGBA")
            page = Image.new("RGBA", img.size, "white")  # a see-through PNG would turn black
            img = Image.alpha_composite(page, img)
        img = img.convert("RGB")
        img.thumbnail((LONGEST_SIDE, LONGEST_SIDE))
        plain = Image.new("RGB", img.size)
        plain.paste(img)
        out = io.BytesIO()
        plain.save(out, "JPEG", quality=85, optimize=True)
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise NOT_A_PHOTO from exc
    return Picture(out.getvalue(), plain.width, plain.height)


def _check_open(ncr: Ncr, section: str) -> None:
    """The approved 8D can't change; after approval only the fix is still photographed."""
    if ncr.status in WRITING if section != FIX else ncr.status == "approved":
        return
    when = "once the 8D is approved" if section == FIX else "until the 8D is sent for approval"
    raise AppError(409, "wrong_step", f"Photos of {section} can only change {when}.")


async def add(
    sessions: Sessions,
    store: ObjectStore,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    section: str,
    caption: str,
    data: bytes,
    ip: str | None,
) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        _check_open(await load_ncr(s, actor, ncr_id), section)  # before storing anything
    picture = await anyio.to_thread.run_sync(clean, data)
    photo_id = uuid.uuid4()
    key = f"{actor.tenant_id}/ncr-photos/{ncr_id}/{photo_id}.jpg"
    await store.put(key, picture.data, "image/jpeg")
    try:
        async with tenant_transaction(sessions, context_of(actor.session)) as s:
            ncr = await load_ncr(s, actor, ncr_id, lock=True)
            _check_open(ncr, section)
            if len(await repository.photos(s, ncr.id)) >= MAX_PER_NCR:
                raise AppError(
                    409, "photos_full", f"An 8D holds {MAX_PER_NCR} photos. Remove one first."
                )
            await repository.add_photo(
                s,
                NcrPhoto(
                    id=photo_id,
                    tenant_id=actor.tenant_id,
                    plant_id=ncr.plant_id,
                    ncr_id=ncr.id,
                    section=section,
                    caption=caption,
                    storage_key=key,
                    width=picture.width,
                    height=picture.height,
                    added_by=actor.user_id,
                ),
            )
            said = {"photo_id": str(photo_id), "section": section, "caption": caption}
            await audit_ncr(s, actor, ncr, "ncr.photo_added", said, ip)
    except BaseException:
        with anyio.CancelScope(shield=True):
            await store.delete(key)  # nothing points at it
        raise
    return await get_detail(sessions, actor, ncr_id)


async def remove(
    sessions: Sessions,
    store: ObjectStore,
    actor: Actor,
    ncr_id: uuid.UUID,
    photo_id: uuid.UUID,
    *,
    ip: str | None,
) -> NcrDetail:
    """Deletes the picture for good: a photo can show a person who never agreed to it."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        photo = await repository.get_photo(s, photo_id)
        if photo is None or photo.ncr_id != ncr.id:
            raise NOT_FOUND
        _check_open(ncr, photo.section)
        key = photo.storage_key
        said = {"photo_id": str(photo.id), "section": photo.section, "caption": photo.caption}
        await repository.delete_photo(s, photo)
        await audit_ncr(s, actor, ncr, "ncr.photo_removed", said, ip)
    await store.delete(key)
    return await get_detail(sessions, actor, ncr_id)


async def read(
    sessions: Sessions, store: ObjectStore, actor: Actor, ncr_id: uuid.UUID, photo_id: uuid.UUID
) -> bytes:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
        photo = await repository.get_photo(s, photo_id)
        if photo is None or photo.ncr_id != ncr.id:
            raise NOT_FOUND
        key = photo.storage_key
    try:
        return await store.get(key)
    except ObjectMissing:
        raise NOT_FOUND from None


async def read_all(
    sessions: Sessions, store: ObjectStore, actor: Actor, ncr_id: uuid.UUID
) -> dict[str, bytes]:
    """Every picture of one NCR by photo id, for the PDF and Word files. One that storage lost
    is left out; the file says so in its place."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
        keys = {str(p.id): p.storage_key for p in await repository.photos(s, ncr.id)}
    out: dict[str, bytes] = {}
    for photo_id, key in keys.items():
        try:
            out[photo_id] = await store.get(key)
        except ObjectMissing:
            continue
    return out
