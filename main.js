"use strict";
const repo = "https://github.com/xlistenz/SO-ARM103_Unseen_Hand";
const raw = "./downloads/";
const selector = document.querySelector("#lang");
const options = [...selector.options].map(o => o.value);
const url = new URL(location.href);
const preference = url.searchParams.get("lang");
const browser = navigator.language.split("-")[0];
const lang = options.includes(preference) ? preference :
  browser === "zh" ? "zh-TW" : options.includes(browser) ? browser : "en";
document.documentElement.lang = lang;
document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
selector.value = lang;
selector.addEventListener("change", () => {
  url.searchParams.set("lang",selector.value);
  location.assign(url);
});
const keys = "print build prototype summary inspect leader follower status camera replace start order first part second hardware third wire service lens check full list single fit overview catalogue gallery sample purple green orange red ribs covers gripper".split(" ");
const values = translations[lang].split("|");
const labels = Object.fromEntries(keys.map((k,i) => [k,values[i]]));
const guideHeading = {
  "zh-TW":"3D 組裝與藏線", en:"3D assembly & wiring", ja:"3D 組み立てと配線",
  hi:"3D असेंबली और वायरिंग", es:"Montaje y cableado en 3D", fr:"Montage et câblage 3D",
  ar:"التجميع والتمديدات ثلاثية الأبعاد", bn:"থ্রিডি সংযোজন ও তার সংযোগ", ru:"3D-сборка и проводка",
  pt:"Montagem e cablagem 3D", id:"Perakitan dan pengabelan 3D"
};
document.querySelectorAll("[data-assembly]").forEach(el => el.textContent = guideHeading[lang]);
document.querySelectorAll("[data-arm]").forEach(el => {
  const view = lang === "zh-TW" ? lang : "en";
  el.href = "./assembly/?lang=" + view + "#" + el.dataset.arm + "/" + (el.dataset.step || "prep");
});
document.querySelectorAll("[data-t]").forEach(el => el.textContent = labels[el.dataset.t]);
document.querySelectorAll("[data-alt]").forEach(el => el.alt = labels[el.dataset.alt]);
document.querySelectorAll("[data-doc]").forEach(el => el.href = repo + "/blob/main/docs/" + lang + "/" + el.dataset.doc + ".md");
document.querySelector("#checklist").href = "./Checklist.html#" + lang;
document.querySelector("meta[name=description]").content = labels.summary + " F50I · " + labels.camera;
const files = [
  ["sample","#777d8c","00_Calibration"],
  ["purple","#8254cc","01_Leader_Purple"],
  ["green","#129461","02_Leader_Green"],
  ["orange","#f57a22","03_Follower_Orange"],
  ["red","#de3737","04_Follower_Red"]
];
files.forEach(([key,color,name],i) => {
  const version = i === 3 ? "v0.2.2" : "v0.2.1";
  const link = document.createElement("a");
  link.className = "file";
  link.href = raw + name + "_X1C_PETG_04_UH02H.3mf";
  link.download = name + "_X1C_PETG_04_UH02H.3mf";
  link.innerHTML = '<span class="swatch"></span><span><small></small></span><b dir="ltr">3MF ↓</b>';
  link.style.setProperty("--color",color);
  link.children[1].append(labels[key]);
  link.querySelector("small").textContent = "0" + i + (i ? " / " + version : "");
  document.querySelector("#projects").append(link);
});
for (const [file,key] of [["02_Branch_frame","ribs"],["04_Cable_covers","covers"],["06_Parallel_gripper","gripper"]]) {
  const link = document.createElement("a");
  const img = new Image(2880,1620);
  img.alt = "";
  img.loading = "lazy";
  link.href = img.src = "./gallery/" + file + ".png";
  link.append(img,labels[key]);
  document.querySelector("#gallery").append(link);
}
