# Learnings

- Gradient stops in Figma paint styles can be bound to colour variables (gradientStops[i].boundVariables.color). That makes brand gradients mode-aware without separate light and dark styles.
- `resize()` after setting `textAutoResize = "HEIGHT"` sets the text box back to a fixed height. Resize first, then set HEIGHT.
- `figma.createAutoLayout` frames that are given a width with resize() become fixed on the primary axis too. Set primaryAxisSizingMode = "AUTO" afterwards.
- An instance's sublayer can't change layoutMode (the call fails silently). Detach, or add a variant.
- The Figma "Waitlist form" component (6:237) still has the pre-launch copy ("Join the waitlist" button, older note). The live code says "Get early access", "you@yourplant.com" and "No newsletters…". The new frames override this copy; the master is unchanged.
