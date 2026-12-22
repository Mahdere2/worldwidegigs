const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

async function loadBoard() {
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
        focus() { this.focused = true; },
        addEventListener(event, handler) { this[event] = handler; }
      };
    }
  };
  const fetch = async () => ({ ok: true, json: () => ({ listings }) });
  const script = fs.readFileSync(path.join(__dirname, "../app.js"), "utf8");
  vm.runInNewContext(script, { document, fetch, URL });
  await new Promise(resolve => setImmediate(resolve));

  return fields;
}

test("search includes optional card details and respects the platform filter", async () => {
  const fields = await loadBoard();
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

test("clearing an empty search restores all filters, results and keyboard focus", async () => {
  const fields = await loadBoard();
  const selected = { platform: "A", eligibility: "nigeria", category: "data", "pay-band": "band_25_50", "link-type": "direct" };
  for (const [id, value] of Object.entries(selected)) fields[id].value = value;
  fields.sort.value = "pay";
  fields["pay-stated"].checked = true;
  fields.search.value = "no such role";
  fields.search.input();
  assert.match(fields.jobs.innerHTML, /<button[^>]*id="clear-empty-filters"[^>]*>Clear filters<\/button>/);

  fields.jobs.click({ target: { id: "clear-empty-filters" } });
  assert.equal(fields.search.value, "");
  for (const id of Object.keys(selected)) assert.equal(fields[id].value, "all");
  assert.equal(fields.sort.value, "checked");
  assert.equal(fields["pay-stated"].checked, false);
  assert.equal(fields.search.focused, true);
  assert.match(fields.results.innerHTML, /<strong>2<\/strong> of <strong>2<\/strong>/);
});
