# Palette Role Contrast

Check semantic color roles against the backgrounds where they actually appear. Body text can pass against the main surface while sidebar headings or column labels fail. This fixture checker evaluates every role across every supplied palette and reports the exact ratio and pass/fail independently.

```json
{
  "palettes": {
    "light": {"text":"#333333", "main":"#FFFFFF", "dim":"#999999", "sidebar":"#EEEEEE"},
    "dark": {"text":"#EEEEEE", "main":"#181818", "dim":"#555555", "sidebar":"#252525"}
  },
  "roles": [
    {"name":"body", "fg":"text", "bg":"main"},
    {"name":"sidebar heading", "fg":"dim", "bg":"sidebar", "min":4.5}
  ]
}
```

`python palette_role_contrast.py < fixture.json` (PowerShell: `Get-Content fixture.json -Raw | python palette_role_contrast.py`). Threshold defaults to 4.5, but roles can provide a project-specific minimum. Comparison uses the unrounded value; output is JSON, exit 0 if all pass, 1 for a failing pair, 2 for invalid/missing data.

Uses the sRGB relative luminance and contrast ratio from [W3C WCAG 2.2 contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum). The 4.5:1 default is for ordinary text; use 3 only when appropriate for the role. Opaque `#RRGGBB` tokens only. Does not infer semantic roles, choose a palette fix, composite transparency/gradients, inspect fonts, or establish WCAG conformance for an actual interface. It is an offline palette check, not a rendering audit.

Python 3.10+; `python -m unittest -v` covers exact contrast, threshold boundaries, synthetic light/dark matrices, missing roles and CLI. No dependencies or copied application palettes.
