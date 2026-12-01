// Mock `bru` and `req` for running generated Bruno scripts under Node.
// Input (stdin, JSON): {"script": "...", "iterations": N, "env": "DEV", "url": "/p"}
//   or "scripts": ["...", {"code": "...", "readonly": true}] run in order on one state
//   (a folder script, then a request script). A "readonly" script gets a `req` whose
//   setBody and setUrl throw: a folder script also runs before the fixed request, so
//   it may only set variables.
// Output (stdout, JSON): [{"vars": {...}, "body": <value or null>, "url": "..."}, ...]
const input = JSON.parse(require("fs").readFileSync(0, "utf8"));
const scripts = (input.scripts || [input.script]).map((s) =>
  typeof s === "string" ? { code: s, readonly: false } : s
);
const out = [];
for (let i = 0; i < (input.iterations || 1); i++) {
  const state = { env: input.env || "DEV", vars: {}, body: null, url: input.url || "" };
  const bru = {
    getEnvName: () => state.env,
    setVar: (k, v) => { state.vars[k] = v; },
    getVar: (k) => state.vars[k],
    deleteVar: (k) => { delete state.vars[k]; },
    getAllVars: () => ({ ...state.vars }),
  };
  for (const script of scripts) {
    const deny = (name) => () => { throw new Error(name + " called by a read-only script"); };
    const req = {
      setBody: script.readonly ? deny("setBody") : (b) => { state.body = b; },
      setUrl: script.readonly ? deny("setUrl") : (u) => { state.url = u; },
      getUrl: () => state.url,
      setHeader: () => {},
    };
    new Function("bru", "req", script.code)(bru, req);
  }
  out.push({ vars: state.vars, body: state.body, url: state.url });
}
process.stdout.write(JSON.stringify(out));
