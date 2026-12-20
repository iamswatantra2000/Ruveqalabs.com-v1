# Vision AI team (2)

**Mission:** add what cameras see to what the MES records. Defect images become evidence the 8D
can cite, and every AI claim stays grounded in a real record.

| Seat | Member | Owns |
|---|---|---|
| Vision AI Lead | **Aditi** (was Industrial AI Engineer, MES team) | Vision AI strategy, and the evals and pass bars for all AI in the product. Still owns the MES-to-evidence pipeline (timelines, "what changed" between good and bad units, citations to MES records, AI shown in Iris violet), and now adds image evidence: which defects are worth imaging, how an image links to `serial_no` and `line + station + ts`, eval sets so the AI never invents a finding. Calls go only through `ai_gateway`. |
| Computer Vision Engineer | **Farhan** (new) | The image pipeline: capture and upload, storage in the object store (SeaweedFS locally), labelling guide and synthetic or public defect datasets, classification and segmentation models, confidence thresholds, edge versus cloud inference, model cards. Brief: `.claude/agents/computer-vision-engineer.md`. |

**Rules:** no images from any real plant without a written client agreement (Ananya checks).
Public datasets need their licence noted. Every model has an eval with a pass bar before it
reaches a screen, and no AI output is shown without its source.

**First slice ("done"):** one synthetic BRK-220 crack image is attached to a serial and shown
as a cited evidence card in an investigation, with an eval that checks the link is right.

**Hand-offs:** data model and image tables → Priya (MES) with Kiran (Architects). Screens →
Designers, then Developers. GPU and hosting → Yash (Deployment). AI governance → Elena.
AI architecture (models, gateway contract, prompts, agents) → Nikhil (Architects).
