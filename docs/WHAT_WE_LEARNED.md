# What We Learned

- `forced_tools` is the right lever for an audit agent: the model cannot
  answer from vibes, it must run the checks first.
- Deterministic Python scoring (model only narrates) makes the verdict
  reproducible and unit-testable without a model.
- A leaked secret must override the score: instant NO-GO.
- The echo provider is easy to mistake for a real run; demos must label
  provider + model explicitly.
- On a small machine, first local run is dominated by model provisioning
  (weights/RAM), not SDK code; a documented tiny-model path would help
  participants without Portal access.
