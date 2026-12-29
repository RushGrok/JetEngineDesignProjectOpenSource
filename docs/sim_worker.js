// Runs the wasm solver off the main thread so solves don't stall animation.
let modPromise = null;
function load() {
  if (!modPromise) {
    modPromise = (async () => {
      importScripts("turbojet_sim.js?v=fuel-schedule-1");
      return await createTurbojetSim({
        locateFile: (file, prefix) => prefix + file + (file.endsWith(".wasm") ? "?v=fuel-schedule-1" : "")
      });
    })();
  }
  return modPromise;
}
onmessage = async (e) => {
  const { id, kind, body } = e.data;
  try {
    const mod = await load();
    const json = kind === "spec"
      ? mod.ccall("sim_spec_json", "string", [], [])
      : mod.ccall("sim_solve_json", "string", ["string"], [JSON.stringify(body)]);
    postMessage({ id, json });
  } catch (err) {
    postMessage({ id, error: String(err) });
  }
};
load().then(() => postMessage({ ready: true }), err => postMessage({ ready: false, error: String(err) }));
