/* WorldwideGigs: render verified listings and run search, filters and sorting. */
(function () {
  "use strict";
  var els = {};
  ["jobs","results","updated","search","platform","eligibility","category","pay-band","link-type","sort","pay-stated","clear","stat-total","stat-nigeria","stat-worldwide","stat-checked"].forEach(function (id) { els[id] = document.getElementById(id); });
  var allJobs = [];
  var MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];

  function esc(value) {
    return String(value == null ? "" : value).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");
  }
  function safeUrl(value) {
    try {
      var url = new URL(String(value || ""));
      return url.protocol === "https:" ? url.href : "#";
    } catch (e) { return "#"; }
  }
  function safeLogo(value) {
    var logo = String(value || "");
    return /^assets\/logos\/[A-Za-z0-9._-]+\.(png|svg|jpg|jpeg|webp|ico)$/.test(logo) ? logo : "";
  }
  function formatDate(iso) {
    if (!iso) return "";
    var p = String(iso).split("-");
    if (p.length !== 3) return "";
    var month = MONTHS[parseInt(p[1], 10) - 1];
    if (!month) return "";
    return parseInt(p[2], 10) + " " + month + " " + p[0];
  }
  function payValue(job) {
    if (!job.pay) return -1;
    var nums = String(job.pay).replace(/,/g, "").match(/\d+(?:\.\d+)?/g);
    if (!nums) return -1;
    var max = Math.max.apply(null, nums.map(Number));
    if (/per year|\/yr/i.test(job.pay)) return max / 2080;
    if (/per month/i.test(job.pay)) return max / 160;
    return max;
  }
  function filters() {
    return {
      q: els.search.value.trim().toLowerCase(),
      platform: els.platform.value,
      eligibility: els.eligibility.value,
      category: els.category.value,
      payBand: els["pay-band"].value,
      linkType: els["link-type"].value,
      sort: els.sort.value,
      payStated: els["pay-stated"].checked
    };
  }
  function matches(job, f) {
    if (f.q) {
      var hay = [job.title, job.platform, job.description, job.category, job.eligibility,
        job.pay, job.contract_type, job.hours].join(" ").toLowerCase();
      if (hay.indexOf(f.q) === -1) return false;
    }
    if (f.platform !== "all" && job.platform !== f.platform) return false;
    if (f.eligibility !== "all" && job.eligibility_group !== f.eligibility) return false;
    if (f.category !== "all" && job.category !== f.category) return false;
    if (f.payBand !== "all" && job.pay_band !== f.payBand) return false;
    if (f.linkType !== "all" && job.link_type !== f.linkType) return false;
    if (f.payStated && !job.pay) return false;
    return true;
  }
  function sortJobs(jobs, mode) {
    return jobs.slice().sort(function (a, b) {
      if (mode === "pay") return payValue(b) - payValue(a) || String(a.title).localeCompare(String(b.title));
      if (mode === "closing") {
        if (!a.closing_date && !b.closing_date) return String(a.title).localeCompare(String(b.title));
        if (!a.closing_date) return 1;
        if (!b.closing_date) return -1;
        return String(a.closing_date).localeCompare(String(b.closing_date));
      }
      return String(b.checked_date || "").localeCompare(String(a.checked_date || "")) || payValue(b) - payValue(a);
    });
  }
  function initials(platform) {
    return String(platform || "?").split(/\s+/).map(function (w) { return w.charAt(0); }).join("").slice(0, 2).toUpperCase();
  }
  function card(job) {
    var logoPath = safeLogo(job.logo);
    var logo = logoPath
      ? '<img class="job-logo" src="' + esc(logoPath) + '" alt="' + esc(job.platform) + ' logo" loading="lazy" width="48" height="48">'
      : '<span class="job-logo job-initials" aria-hidden="true">' + esc(initials(job.platform)) + "</span>";
    var pay = job.pay ? '<span class="chip chip-pay">' + esc(job.pay) + "</span>" : '<span class="chip chip-muted">Pay not stated</span>';
    var category = job.category === "platform" ? "Platform to join" : job.category;
    var linkLabel = job.link_type === "referral" ? "Referral link" : "Direct apply";
    var facts = [];
    if (job.hours) facts.push(job.hours);
    if (job.contract_type) facts.push(job.contract_type);
    if (job.checked_date) facts.push("Checked " + formatDate(job.checked_date));
    if (job.closing_date) facts.push("Closes " + formatDate(job.closing_date));
    var badgeClass = job.eligibility_group === "not_confirmed" ? "badge badge-warn" : "badge";
    return '<article class="job-card">' +
      '<div class="job-head">' + logo + '<div><h3>' + esc(job.title) + '</h3><p class="job-platform">' + esc(job.platform) + "</p></div></div>" +
      '<div class="job-meta">' + pay + '<span class="chip">' + esc(category) + '</span><span class="chip chip-link">' + esc(linkLabel) + "</span></div>" +
      '<p class="job-desc">' + esc(job.description) + "</p>" +
      '<p class="job-eligibility"><span class="' + badgeClass + '">' + esc(job.eligibility || "Eligibility not confirmed") + "</span></p>" +
      (facts.length ? '<p class="job-facts">' + esc(facts.join(" · ")) + "</p>" : "") +
      (job.note ? '<p class="job-note">' + esc(job.note) + "</p>" : "") +
      '<a class="job-apply" href="' + esc(safeUrl(job.apply_url)) + '" target="_blank" rel="noopener noreferrer" aria-label="Apply for ' + esc(job.title) + " at " + esc(job.platform) + '">Apply on ' + esc(job.platform) + "</a>" +
      "</article>";
  }
  function render() {
    var f = filters();
    var shown = sortJobs(allJobs.filter(function (job) { return matches(job, f); }), f.sort);
    els.jobs.innerHTML = shown.length ? shown.map(card).join("") : '<p class="empty">No roles match your filters. Try a wider search. <button type="button" class="clear empty-clear" id="clear-empty-filters">Clear filters</button></p>';
    els.results.innerHTML = "Showing <strong>" + shown.length + "</strong> of <strong>" + allJobs.length + "</strong> " + (allJobs.length === 1 ? "role" : "roles");
  }
  function fillPlatforms() {
    var names = Array.from(new Set(allJobs.map(function (j) { return j.platform; }))).sort();
    names.forEach(function (name) {
      var option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      els.platform.appendChild(option);
    });
  }
  function setStats(lastUpdated) {
    els["stat-total"].textContent = allJobs.length;
    els["stat-nigeria"].textContent = allJobs.filter(function (j) { return j.eligibility_group === "nigeria"; }).length;
    els["stat-worldwide"].textContent = allJobs.filter(function (j) { return j.eligibility_group === "worldwide"; }).length;
    els["stat-checked"].textContent = formatDate(lastUpdated) || "Regularly";
    if (lastUpdated) els.updated.textContent = "Listings checked " + formatDate(lastUpdated) + ". Confirm details on the hiring platform before applying.";
  }
  ["search"].forEach(function (id) { els[id].addEventListener("input", render); });
  ["platform","eligibility","category","pay-band","link-type","sort","pay-stated"].forEach(function (id) { els[id].addEventListener("change", render); });
  function clearFilters() {
    els.search.value = "";
    ["platform","eligibility","category","pay-band","link-type"].forEach(function (id) { els[id].value = "all"; });
    els.sort.value = "checked";
    els["pay-stated"].checked = false;
    render();
  }
  els.clear.addEventListener("click", clearFilters);
  els.jobs.addEventListener("click", function (event) {
    if (event.target.id !== "clear-empty-filters") return;
    clearFilters();
    els.search.focus();
  });

  fetch("data/jobs.json")
    .then(function (response) {
      if (!response.ok) throw new Error("Listings could not be loaded");
      return response.json();
    })
    .then(function (data) {
      allJobs = Array.isArray(data.listings) ? data.listings : [];
      fillPlatforms();
      setStats(data.last_updated);
      render();
    })
    .catch(function () {
      els.jobs.innerHTML = '<p class="empty">Listings could not be loaded. Please try again later.</p>';
      els.results.textContent = "";
    });
})();
