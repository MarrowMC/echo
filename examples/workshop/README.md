# Echo workshop

This is a Blood workspace example, not a Minecraft installation. In the workspace root (the folder with `workspace.blood`), run `blood test examples/workshop`, then `blood run workshop.main`. No Minecraft or Marrow SDK is required. The toolchain version is pinned in the workspace.

1. Edit `campfire()` in `examples/workshop/src/main.blood`. The command checks your card and prints JSON. Save that output as `workshop/campfire.json` under your content folder. The filename supplies the identity; use a new publisher folder and update the test IDs for your own mod.
2. Run the tests in `examples/workshop/tests/first_tests.blood`. They demonstrate an add-on page, its link to the original recipe, and a live reading. Replace the example sampling callback with your own source. This library does not open screens or grant game access.
3. For a game mod, keep `packages/echo` in your workspace, add `Dep { name: "echo", caps: [] }` to your package and `"echo"` to the dependencies in your Marrow mod manifest. Use the [field guide](https://github.com/MarrowMC/echo/tree/main/examples/fieldguide) as an example client. The workspace includes a copy of Echo, not a link to the checkout.
