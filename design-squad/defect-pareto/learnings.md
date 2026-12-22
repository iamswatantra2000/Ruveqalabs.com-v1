# Learnings · Defect Pareto

- A rectangle inside a component instance can't be resized per instance; making its parent auto-layout and setting the parent's padding per instance gives each row its own bar length.
- Copying the capability frames kept the top bar, wash, period switch and states, but the top bar's page name sits in a nested instance and has to be changed separately.
