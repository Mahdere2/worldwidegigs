const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

test("search includes optional card details and respects the platform filter", async () => {
  const listings = [
    { platform: "A", title: "Editor", pay: "$27/hr", contract_type: "Contractor", hours: "Flexible" },
    { platform: "B", title: "Writer" }
  ];
  const fields = {};
  const document = {
    createElement: () => ({}),
    getElementById(id) {
      return fields[id] = {
        value: id === "search" ? "" : "all",
        appendChild() {},
        addEventListener(event, handler) { this[event] = handler; }
      };
    }
  };
  const fetch = async () => ({ ok: true, json: () => ({ listings }) });
  const script = fs.readFileSync(path.join(__dirname, "../app.js"), "utf8");
  vm.runInNewContext(script, { document, fetch, URL });
  await new Promise(resolve => setImmediate(resolve));

  function search(query) {
    fields.search.value = query;
    fields.search.input();
    return fields.jobs.innerHTML;
  }
  for (const query of ["$27", "contractor", " FLEXIBLE "]) {
    assert.match(search(query), /Editor/);
    assert.doesNotMatch(fields.jobs.innerHTML, /Writer/);
  }
  assert.doesNotMatch(search("undefined"), /Writer/);
  fields.platform.value = "B";
  assert.doesNotMatch(search("contractor"), /Editor/);
  assert.match(search(""), /Writer/);
  assert.doesNotMatch(fields.jobs.innerHTML, /Editor/);
  fields.clear.click();
  assert.match(fields.results.innerHTML, /<strong>2<\/strong> of <strong>2<\/strong>/);
});
