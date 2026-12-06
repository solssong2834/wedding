(() => {
  const W = window.WEDDING, G = window.GALLERY || [];
  const $ = (s) => document.querySelector(s);
  const get = (path) => path.split(".").reduce((o, k) => (o == null ? o : o[k]), W);
  const el = (tag, attrs = {}, text) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (text != null) n.textContent = text;
    return n;
  };
  const img = (name, thumb) => (thumb ? "images/thumb/" : "images/") + encodeURI(name);
  const toast = (msg) => {
    const t = $("#toast"); t.textContent = msg; t.classList.add("on");
    clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("on"), 2000);
  };
  const copy = async (text, msg) => {
    try { await navigator.clipboard.writeText(text); }
    catch { const ta = el("textarea"); ta.value = text; document.body.append(ta); ta.select(); document.execCommand("copy"); ta.remove(); }
    toast(msg || "복사되었습니다");
  };
  const siteUrl = () => W.siteUrl || location.href.split("#")[0];

  if (W.theme) document.body.classList.add("theme-" + W.theme);

  // 텍스트 채우기
  document.querySelectorAll("[data-f]").forEach((n) => { n.textContent = get(n.dataset.f) ?? ""; });

  // 사진
  const has = (n) => n && (G.some((p) => p.src === n) || (window.EXTRA_PHOTOS || []).includes(n));
  const pick = (n, i) => (has(n) ? n : G[i] ? G[i].src : "");
  if (W.heroStyle === "card") {
    $("#heroCard").hidden = false; $("#heroPhoto").hidden = true;
    $("#heroCardImg").src = "images/" + (W.photos.heroCard || "design/hero.jpg");
  } else if (W.heroStyle === "arch") {
    $("#heroArch").hidden = false; $("#heroPhoto").hidden = true;
    $("#heroArchImg").src = img(pick(W.photos.cover, 0));
  } else if (W.heroStyle === "script") {
    $("#heroScript").hidden = false; $("#heroPhoto").hidden = true;
    $("#heroScriptImg").src = img(pick(W.photos.heroScript || W.photos.cover, 0));
  } else {
    $("#coverImg").src = img(pick(W.photos.cover, 0));
  }
  $("#groomImg").src = img(pick(W.photos.groom, 1), true);
  $("#brideImg").src = img(pick(W.photos.bride, 2), true);
  $("#endingImg").src = img(pick(W.photos.ending, G.length - 1));

  // 달력
  const wedding = new Date(W.date);
  const kst = new Date(wedding.getTime() + 9 * 3600e3); // 한국 시간 기준 날짜
  const y = kst.getUTCFullYear(), m = kst.getUTCMonth(), day = kst.getUTCDate();
  const holidays = { "5-5": 1, "1-1": 1, "3-1": 1, "6-6": 1, "8-15": 1, "10-3": 1, "10-9": 1, "12-25": 1 };
  const cal = $("#calendar");
  cal.append(el("p", { class: "cal-month" }, String(m + 1).padStart(2, "0")));
  const grid = el("div", { class: "grid" });
  ["일", "월", "화", "수", "목", "금", "토"].forEach((d, i) => grid.append(el("div", { class: "dow" + (i === 0 ? " sun" : i === 6 ? " sat" : "") }, d)));
  const first = new Date(Date.UTC(y, m, 1)).getUTCDay(), last = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
  for (let i = 0; i < first; i++) grid.append(el("div"));
  for (let d = 1; d <= last; d++) {
    const dow = (first + d - 1) % 7;
    const cls = ["d", dow === 0 ? "sun" : dow === 6 ? "sat" : "", holidays[`${m + 1}-${d}`] ? "hol" : "", d === day ? "wd" : ""].join(" ");
    const c = el("div", { class: cls }); c.append(el("span", {}, d)); grid.append(c);
  }
  cal.append(grid);

  // 카운트다운 / D-day
  const cd = $("#countdown"), dd = $("#dday");
  const units = [["DAYS", 864e5], ["HOUR", 36e5], ["MIN", 6e4], ["SEC", 1e3]];
  const boxes = units.map(([label]) => { const b = el("div"); b.append(el("b", {}, "0"), el("small", {}, label)); cd.append(b); return b.firstChild; });
  const tick = () => {
    let diff = wedding - Date.now();
    const names = `${W.groom.first} ♥ ${W.bride.first}`;
    const kstDay = (t) => Math.floor((t + 9 * 3600e3) / 864e5); // 한국 날짜 기준 일수
    const days = kstDay(wedding.getTime()) - kstDay(Date.now());
    if (diff > 0) {
      units.forEach(([, ms], i) => { boxes[i].textContent = Math.floor(diff / ms); diff %= ms; });
      dd.innerHTML = days > 0 ? `${names}의 결혼식이 <em>${days}일</em> 남았습니다` : `오늘, ${names}의 결혼식에 초대합니다`;
    } else {
      cd.hidden = true;
      const days = kstDay(Date.now()) - kstDay(wedding.getTime()) + 1;
      dd.innerHTML = `${names}, 함께한 지 <em>${days}일</em>째`;
      clearInterval(timer);
    }
  };
  const timer = setInterval(tick, 1000); tick();

  // 캘린더 추가 (.ics)
  $("#addCal").onclick = () => {
    const f = (d) => d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
    const end = new Date(wedding.getTime() + 2 * 3600e3);
    const ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//wedding//KO", "BEGIN:VEVENT",
      `UID:wedding-${f(wedding)}@invitation`, `DTSTAMP:${f(new Date())}`, `DTSTART:${f(wedding)}`, `DTEND:${f(end)}`,
      `SUMMARY:${W.groom.name} ♥ ${W.bride.name} 결혼식`, `LOCATION:${W.venue.name} ${W.venue.hall}\\, ${W.venue.address}`,
      `DESCRIPTION:${siteUrl()}`, "BEGIN:VALARM", "TRIGGER:-P1D", "ACTION:DISPLAY", "DESCRIPTION:내일 결혼식", "END:VALARM",
      "END:VEVENT", "END:VCALENDAR"].join("\r\n");
    const a = el("a", { href: URL.createObjectURL(new Blob([ics], { type: "text/calendar" })), download: "wedding.ics" });
    document.body.append(a); a.click(); a.remove();
  };

  // 갤러리
  const gal = $("#gallery"), PREVIEW = 9;
  G.forEach((p, i) => {
    const b = el("button", { "aria-label": `사진 ${i + 1}` });
    if (i >= PREVIEW) b.hidden = true;
    const im = el("img", { src: img(p.src, true), alt: "", loading: "lazy" });
    b.append(im); b.onclick = () => openLb(i); gal.append(b);
  });
  if (G.length > PREVIEW) {
    const more = $("#moreGallery"); more.hidden = false;
    more.onclick = () => { gal.querySelectorAll("button[hidden]").forEach((b) => (b.hidden = false)); more.hidden = true; };
  }

  // 라이트박스
  const lb = $("#lightbox"), lbImg = $("#lbImg");
  let cur = 0;
  const show = (i) => {
    cur = (i + G.length) % G.length;
    lbImg.src = img(G[cur].src);
    $("#lbCount").textContent = `${cur + 1} / ${G.length}`;
    [cur - 1, cur + 1].forEach((j) => { new Image().src = img(G[(j + G.length) % G.length].src); });
  };
  const openLb = (i) => { show(i); lb.hidden = false; document.body.style.overflow = "hidden"; history.pushState({ lb: 1 }, ""); };
  const closeLb = (fromPop) => { if (lb.hidden) return; lb.hidden = true; document.body.style.overflow = ""; if (!fromPop) history.back(); };
  window.addEventListener("popstate", () => closeLb(true));
  lb.querySelector(".lb-close").onclick = () => closeLb();
  lb.querySelector(".lb-prev").onclick = () => show(cur - 1);
  lb.querySelector(".lb-next").onclick = () => show(cur + 1);
  lb.addEventListener("click", (e) => { if (e.target === lb) closeLb(); });
  document.addEventListener("keydown", (e) => {
    if (lb.hidden) return;
    if (e.key === "Escape") closeLb(); else if (e.key === "ArrowLeft") show(cur - 1); else if (e.key === "ArrowRight") show(cur + 1);
  });
  let sx = null;
  lb.addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener("touchend", (e) => {
    if (sx == null) return; const dx = e.changedTouches[0].clientX - sx; sx = null;
    if (Math.abs(dx) > 45) show(cur + (dx < 0 ? 1 : -1));
  });

  // 오시는 길
  const V = W.venue, place = `${V.name} ${V.hall}`, q = encodeURIComponent(place);
  $("#mapFrame").src = `https://maps.google.com/maps?q=${q}&ll=${V.lat},${V.lng}&z=16&hl=ko&output=embed`;
  $("#naverMap").href = `https://map.naver.com/p/search/${q}`;
  $("#kakaoMap").href = `https://map.kakao.com/link/to/${q},${V.lat},${V.lng}`;
  $("#tmap").href = `tmap://route?goalname=${q}&goalx=${V.lng}&goaly=${V.lat}`;
  $("#copyAddr").onclick = () => copy(V.address, "주소가 복사되었습니다");
  if (V.tel) { const t = $("#venueTel"); t.textContent = `Tel. ${V.tel}`; t.href = `tel:${V.tel}`; }
  const tr = $("#transport");
  (V.transport || []).forEach((x) => tr.append(el("dt", {}, x.title), el("dd", {}, x.body)));

  // 참석 의사
  const form = $("#rsvpForm"), msg = $("#rsvpMsg");
  if (W.rsvp.deadline) $("#rsvpDeadline").textContent = `${W.rsvp.deadline}까지 회신 부탁드립니다`;
  form.addEventListener("change", () => form.classList.toggle("absent", form.attend.value === "불참"));
  if (localStorage.getItem("rsvp-done")) msg.textContent = "이미 참석 의사를 보내주셨어요. 변경 시 다시 보내주시면 됩니다.";
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (form.website.value) return; // 스팸 방지
    const name = form.name.value.trim();
    if (!name) { msg.textContent = "성함을 입력해 주세요."; form.name.focus(); return; }
    if (!W.rsvp.endpoint) { msg.textContent = "아직 접수 준비 중입니다. (config.js 의 rsvp.endpoint 설정 필요)"; return; }
    const absent = form.attend.value === "불참";
    const data = new URLSearchParams({
      side: form.side.value, name, attend: form.attend.value,
      count: absent ? "0" : form.count.value, meal: absent ? "-" : form.meal.value,
      phone: form.phone.value.trim(), message: form.message.value.trim(),
    });
    const btn = form.querySelector("[type=submit]");
    btn.disabled = true; msg.textContent = "보내는 중…";
    try {
      await fetch(W.rsvp.endpoint, { method: "POST", mode: "no-cors", body: data });
      localStorage.setItem("rsvp-done", "1");
      msg.textContent = absent ? "마음 전해주셔서 감사합니다." : `${name}님, 참석 의사 감사합니다. 그날 뵙겠습니다!`;
      form.reset(); form.classList.remove("absent");
    } catch {
      msg.textContent = "전송에 실패했어요. 잠시 후 다시 시도해 주세요.";
    } finally { btn.disabled = false; }
  });

  // 계좌
  const acc = W.accounts || {}, accWrap = $("#accounts");
  [["groom", "신랑측"], ["bride", "신부측"]].forEach(([k, label]) => {
    const list = (acc[k] || []).filter((a) => a.number);
    if (!list.length) return;
    const d = el("details", { class: "acc-group" }); d.append(el("summary", {}, `${label} 계좌번호`));
    list.forEach((a) => {
      const row = el("div", { class: "acc" }), p = el("p");
      p.append(el("small", {}, `${a.role} ${a.name}`), el("br"), document.createTextNode(`${a.bank} ${a.number}`));
      const b = el("button", {}, "복사"); b.onclick = () => copy(`${a.bank} ${a.number} ${a.name}`, "계좌번호가 복사되었습니다");
      row.append(p, b); d.append(row);
    });
    accWrap.append(d);
  });
  $("#accountSec").hidden = !accWrap.children.length;

  // 연락하기
  const people = [
    ["신랑측", [["신랑", W.groom.name, W.groom.phone], ["신랑 아버지", W.groom.father, W.groom.fatherPhone], ["신랑 어머니", W.groom.mother, W.groom.motherPhone]]],
    ["신부측", [["신부", W.bride.name, W.bride.phone], ["신부 아버지", W.bride.father, W.bride.fatherPhone], ["신부 어머니", W.bride.mother, W.bride.motherPhone]]],
  ];
  const cWrap = $("#contacts");
  people.forEach(([grp, list]) => {
    const rows = list.filter((p) => p[2]);
    if (!rows.length) return;
    cWrap.append(el("p", { class: "grp" }, grp));
    rows.forEach(([role, name, tel]) => {
      const r = el("div", { class: "ct" }), s = el("span");
      s.append(el("small", {}, role + " "), document.createTextNode(name));
      const btns = el("span");
      btns.append(el("a", { href: `tel:${tel}` }, "전화"), el("a", { href: `sms:${tel}` }, "문자"));
      r.append(s, btns); cWrap.append(r);
    });
  });
  if (cWrap.children.length) {
    const sheet = $("#contactSheet"), open = $("#openContact");
    open.hidden = false; open.onclick = () => sheet.showModal();
    sheet.querySelector("[data-close]").onclick = () => sheet.close();
    sheet.addEventListener("click", (e) => { if (e.target === sheet) sheet.close(); });
  }

  // 공유
  const title = `${W.groom.name} ♥ ${W.bride.name} 결혼합니다`;
  $("#shareLink").onclick = async () => {
    if (navigator.share) { try { await navigator.share({ title, text: W.dateText, url: siteUrl() }); return; } catch (e) { if (e.name === "AbortError") return; } }
    copy(siteUrl(), "링크가 복사되었습니다");
  };
  if (W.kakaoKey) {
    const s = el("script", { src: "https://t1.kakaocdn.net/kakao_js_sdk/2.7.4/kakao.min.js", crossorigin: "anonymous" });
    s.onload = () => {
      Kakao.init(W.kakaoKey);
      const k = $("#shareKakao"); k.hidden = false;
      const url = siteUrl(), base = url.replace(/[^/]*$/, "");
      k.onclick = () => Kakao.Share.sendDefault({
        objectType: "feed",
        content: { title, description: `${W.dateText}\n${place}`, imageUrl: base + "images/og.jpg", link: { mobileWebUrl: url, webUrl: url } },
        buttons: [{ title: "청첩장 보기", link: { mobileWebUrl: url, webUrl: url } }],
      });
    };
    document.head.append(s);
  }

  // 배경음악
  let playBgm = () => {};
  if (W.bgm) {
    const audio = new Audio(); audio.preload = "none"; audio.src = W.bgm; audio.loop = true; audio.volume = 0.5;
    $("#bgmCredit").hidden = false;
    const b = $("#bgmBtn"); b.hidden = false; b.classList.add("off");
    playBgm = () => audio.play().then(() => b.classList.remove("off")).catch(() => {});
    b.onclick = () => { if (audio.paused) playBgm(); else { audio.pause(); b.classList.add("off"); } };
  }

  // 첫 진입 모션: 왁스 씰 봉투 → 첫 화면 카드가 올라와 그대로 펼쳐짐
  const intro = $("#intro");
  const seenKey = "opened:" + location.pathname;
  if (W.intro !== false && !sessionStorage.getItem(seenKey)) {
    intro.hidden = false;
    document.body.classList.add("intro-on");
    window.scrollTo(0, 0);
    const env = $("#env"), card = $("#envCard");
    const hero = [...document.querySelectorAll(".page > section")].find((n) => !n.hidden);
    const clone = hero.cloneNode(true);
    clone.querySelectorAll("[id]").forEach((n) => n.removeAttribute("id"));
    clone.removeAttribute("id");
    clone.classList.remove("reveal");
    card.append(clone);
    const box = $(".e-back");
    const fit = () => {
      const w = env.clientWidth, h = env.clientHeight, hh = hero.offsetHeight || h, s = 0.72;
      const eTop = box.offsetTop, eH = box.offsetHeight;
      card.style.width = w + "px"; card.style.height = hh + "px";
      clone.style.height = hh + "px";
      card.style.setProperty("--s", s);
      card.style.setProperty("--x", (w * (1 - s)) / 2 + "px");
      card.style.setProperty("--y0", eTop + eH * 0.05 + "px");
      card.style.setProperty("--y1", Math.max(h * 0.06, eTop + eH * 0.93 - hh * s) + "px");
      $("#envClip").style.setProperty("--cb", h - (eTop + eH) + "px");
    };
    fit();
    addEventListener("resize", fit);
    const open = () => {
      if (intro.classList.contains("open")) return;
      intro.classList.add("open");
      sessionStorage.setItem(seenKey, "1");
      if (W.bgmOnOpen) playBgm();
      setTimeout(() => intro.classList.add("expand"), 2250);
      setTimeout(() => { document.body.classList.remove("intro-on"); intro.classList.add("done"); }, 3250);
      setTimeout(() => { removeEventListener("resize", fit); intro.remove(); }, 3700);
    };
    env.addEventListener("click", open);
    env.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
  } else {
    intro.remove();
  }

  // 스크롤 등장 효과
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); } }), { threshold: 0.12 });
  document.querySelectorAll(".reveal").forEach((n) => io.observe(n));
})();
