(function () {
  const html = document.documentElement;
  const lang = (html.getAttribute("lang") || "").toLowerCase();
  const path = window.location.pathname || "";
  const cookie = document.cookie || "";
  const isArabic =
    lang.startsWith("ar") ||
    path.startsWith("/ar/") ||
    cookie.includes("django_language=ar");

  if (isArabic) {
    html.setAttribute("dir", "rtl");
    html.classList.add("rtl");
    if (!lang.startsWith("ar")) {
      html.setAttribute("lang", "ar");
    }
    document.body.classList.add("rtl");
  } else {
    html.classList.remove("rtl");
    document.body.classList.remove("rtl");
  }
})();
