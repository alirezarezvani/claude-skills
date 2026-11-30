// Cmd+click on a local figure link (html, svg, png, jpg, gif, webp): view it enlarged in a pane beside the
// terminal instead of the browser. open.py validates the path again, opens or reuses the viewer pane and renders.
import { appHome, exec, notify } from "herdr";

const FIGURE = /\.(html?|svg|png|jpe?g|gif|webp)$/i;

export async function handleLink(click) {
  const { link, source } = click;
  // Local files only: a remote terminal's path does not exist on this machine.
  if (link.kind !== "file" || !link.path || source.machine || !FIGURE.test(link.path)) return "pass";
  const args = [`${appHome()}/mods/figure-view/open.py`, link.path];
  if (source.pane) args.push("--pane", source.pane);
  let result;
  try {
    result = await exec("python3", args, { timeout: 20000 }); // noqa: SEC-AUDITOR (Herdr's exec spawns a fixed program with an argv list; no code is evaluated)
  } catch (error) {
    notify({ title: "Figure view", body: `Could not start python3: ${error}`, level: "error" });
    return "pass";
  }
  if (result.code === 2) return "pass";          // not a figure the viewer takes: the usual opener gets it
  if (result.code !== 0) {
    notify({
      title: "Figure view",
      body: result.stderr.trim() || "The viewer failed; see ~/.local/state/figure-view/figure-view.log",
      level: "error",
    });
  }
  return "handled";
}
