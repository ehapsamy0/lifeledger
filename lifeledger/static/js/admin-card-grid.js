/**
 * admin-card-grid.js
 *
 * Transforms the Unfold admin result-list table into a visual card grid.
 * Each <tbody> (= one record in Unfold mobile mode) becomes a standalone
 * card with: avatar circle, primary name, subtitle, status badge, and
 * data fields.
 *
 * Works alongside the existing table – hides the table on card-view
 * breakpoints and shows the generated card grid instead.
 */
(function () {
    "use strict";

    /* ── colour palette for avatar circles ─────────────────────── */
    const AVATAR_COLORS = [
        "#8b5cf6", // violet
        "#6366f1", // indigo
        "#3b82f6", // blue
        "#0ea5e9", // sky
        "#14b8a6", // teal
        "#10b981", // emerald
        "#f59e0b", // amber
        "#ef4444", // red
        "#ec4899", // pink
        "#a855f7", // purple
    ];

    function hashColor(str) {
        let h = 0;
        for (let i = 0; i < str.length; i++) {
            h = str.charCodeAt(i) + ((h << 5) - h);
        }
        return AVATAR_COLORS[Math.abs(h) % AVATAR_COLORS.length];
    }

    /* ── field classification ──────────────────────────────────── */
    const BADGE_FIELDS = [
        "field-show_status",
        "field-show_direction",
        "field-show_type",
        "field-show_is_active",
        "field-show_payment_type",
        "field-status",
        "field-direction",
        "field-type",
        "field-is_active",
        "field-payment_type",
    ];

    const MONEY_FIELDS = [
        "field-show_amount",
        "field-show_principal",
        "field-show_total_paid",
        "field-show_remaining",
        "field-show_total_collected",
        "field-show_total_cost",
        "field-show_total_revenue",
        "field-show_net_profit",
        "field-amount",
        "field-principal_amount",
        "field-total_paid",
        "field-remaining_amount",
        "field-total_collected",
    ];

    const SKIP_FIELDS = ["field-action_checkbox", "action-checkbox"];

    function hasClass(td, list) {
        return list.some(
            (f) => td.classList.contains(f) || td.className.includes(f)
        );
    }
    function isBadge(td) {
        return hasClass(td, BADGE_FIELDS);
    }
    function isMoney(td) {
        return hasClass(td, MONEY_FIELDS);
    }
    function isSkip(td) {
        return hasClass(td, SKIP_FIELDS);
    }

    /* ── detect Unfold header cell ─────────────────────────────── */
    function isHeaderCell(td) {
        // Unfold header=True renders a flex div with two stacked text elements
        const flex = td.querySelector("div.flex, div[class*='flex']");
        if (flex) {
            const children = flex.querySelectorAll("span, div, p, a");
            if (children.length >= 2) return true;
        }
        // Also check for td class hint
        if (td.classList.contains("field-show_name")) return true;
        if (td.classList.contains("field-show_party")) return true;
        if (td.classList.contains("field-show_loan")) return true;
        if (td.classList.contains("field-show_category")) return true;
        if (td.classList.contains("field-show_crop")) return true;
        return false;
    }

    /* ── extract header data ───────────────────────────────────── */
    function extractHeader(td) {
        const result = { primary: "", subtitle: "", link: null };

        // Try to find the Unfold header layout (flex container with children)
        const flex =
            td.querySelector("div.flex") ||
            td.querySelector("div[class*='flex']") ||
            td.querySelector("div[class*='items-center']");

        if (flex) {
            const textEls = flex.querySelectorAll(
                "span, div:not([class*='flex']):not([class*='rounded']), p"
            );
            const texts = [];
            textEls.forEach((el) => {
                const t = el.textContent.trim();
                if (t && !el.querySelector("span, div, p")) texts.push(t);
            });
            if (texts.length >= 2) {
                result.primary = texts[0];
                result.subtitle = texts[1];
            } else if (texts.length === 1) {
                result.primary = texts[0];
            }
        }

        // Fallback: just get text content
        if (!result.primary) {
            const a = td.querySelector("a");
            if (a) {
                result.primary = a.textContent.trim();
                result.link = a.getAttribute("href");
            } else {
                result.primary = td.textContent.trim();
            }
        }

        // Get link
        if (!result.link) {
            const a = td.querySelector("a");
            if (a) result.link = a.getAttribute("href");
        }

        return result;
    }

    /* ── extract text / label / link from a cell ───────────────── */
    function cellText(td) {
        const badge =
            td.querySelector("span[class*='bg-']") ||
            td.querySelector("span.label");
        if (badge) return badge.textContent.trim();
        const a = td.querySelector("a");
        if (a) return a.textContent.trim();
        return td.textContent.trim();
    }

    function cellLabel(td) {
        const before = window.getComputedStyle(td, "::before").content;
        if (before && before !== "none" && before !== '""') {
            return before.replace(/^["']|["']$/g, "").trim();
        }
        return "";
    }

    function cellLink(td) {
        const a = td.querySelector("a");
        return a ? a.getAttribute("href") : null;
    }

    /* ── clone badge HTML ──────────────────────────────────────── */
    function cloneBadgeHTML(td) {
        // Try common Unfold badge selectors
        const selectors = [
            "span[class*='bg-']",
            "span.label",
            ".unfold-label",
            "span[class*='text-']",
        ];
        for (const sel of selectors) {
            const el = td.querySelector(sel);
            if (el) {
                const bg = window.getComputedStyle(el).backgroundColor;
                if (bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "transparent") {
                    return el.cloneNode(true);
                }
            }
        }
        // Last resort: find any span with a background
        const spans = td.querySelectorAll("span");
        for (const s of spans) {
            const bg = window.getComputedStyle(s).backgroundColor;
            if (bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "transparent") {
                return s.cloneNode(true);
            }
        }
        return null;
    }

    /* ── build one card ────────────────────────────────────────── */
    function buildCard(tbody) {
        const tds = tbody.querySelectorAll("tr.block > td, tr > td");
        if (!tds.length) return null;

        let headerData = null;
        let badgeEl = null;
        const dataFields = [];

        tds.forEach((td) => {
            if (isSkip(td)) return;

            // 1. Check for header cell (primary name)
            if (!headerData && isHeaderCell(td)) {
                headerData = extractHeader(td);
                return;
            }

            // 2. Check for badge cell
            if (isBadge(td)) {
                if (!badgeEl) badgeEl = cloneBadgeHTML(td);
                // Also add as a data field so it appears in the card body
                const text = cellText(td);
                const label = cellLabel(td);
                if (text) {
                    dataFields.push({
                        label: label,
                        text: text,
                        link: null,
                        isMoney: false,
                        isBadge: true,
                        badgeEl: cloneBadgeHTML(td),
                        className: td.className,
                    });
                }
                return;
            }

            // 3. First text field becomes header if no header found yet
            const text = cellText(td);
            const label = cellLabel(td);
            const link = cellLink(td);

            if (!headerData && text && !isMoney(td)) {
                headerData = { primary: text, subtitle: "", link: link };
                return;
            }

            if (text) {
                dataFields.push({
                    label: label,
                    text: text,
                    link: link,
                    isMoney: isMoney(td),
                    isBadge: false,
                    badgeEl: null,
                    className: td.className,
                });
            }
        });

        if (!headerData || !headerData.primary) return null;

        // ── Build card DOM ──
        const card = document.createElement("article");
        card.className = "ll-card";
        if (headerData.link) card.dataset.href = headerData.link;

        // Make entire card clickable
        if (headerData.link) {
            card.style.cursor = "pointer";
            card.addEventListener("click", function (e) {
                if (e.target.tagName !== "A") {
                    window.location.href = headerData.link;
                }
            });
        }

        // ── Header ──
        const header = document.createElement("div");
        header.className = "ll-card__header";

        // Avatar
        const avatar = document.createElement("div");
        avatar.className = "ll-card__avatar";
        const initial = headerData.primary.charAt(0).toUpperCase();
        avatar.textContent = initial;
        avatar.style.backgroundColor = hashColor(headerData.primary);
        header.appendChild(avatar);

        // Name + subtitle wrapper
        const nameWrap = document.createElement("div");
        nameWrap.className = "ll-card__name-wrap";

        const name = document.createElement("div");
        name.className = "ll-card__name";
        if (headerData.link) {
            const a = document.createElement("a");
            a.href = headerData.link;
            a.textContent = headerData.primary;
            name.appendChild(a);
        } else {
            name.textContent = headerData.primary;
        }
        nameWrap.appendChild(name);

        if (headerData.subtitle) {
            const sub = document.createElement("div");
            sub.className = "ll-card__subtitle";
            sub.textContent = headerData.subtitle;
            nameWrap.appendChild(sub);
        }

        header.appendChild(nameWrap);

        // Badge in header corner
        if (badgeEl) {
            const badgeWrap = document.createElement("div");
            badgeWrap.className = "ll-card__badge";
            badgeWrap.appendChild(badgeEl);
            header.appendChild(badgeWrap);
        }

        card.appendChild(header);

        // ── Body ──
        const visibleFields = dataFields.filter((f) => f.text);
        if (visibleFields.length) {
            const body = document.createElement("div");
            body.className = "ll-card__body";

            visibleFields.forEach((f) => {
                const row = document.createElement("div");
                row.className = "ll-card__field";
                if (f.isMoney) row.classList.add("ll-card__field--money");
                if (f.isBadge) row.classList.add("ll-card__field--badge");

                if (f.label) {
                    const lbl = document.createElement("span");
                    lbl.className = "ll-card__field-label";
                    lbl.textContent = f.label;
                    row.appendChild(lbl);
                }

                const val = document.createElement("span");
                val.className = "ll-card__field-value";

                if (f.isBadge && f.badgeEl) {
                    val.appendChild(f.badgeEl);
                } else if (f.link) {
                    const a = document.createElement("a");
                    a.href = f.link;
                    a.textContent = f.text;
                    val.appendChild(a);
                } else {
                    val.textContent = f.text;
                }
                row.appendChild(val);
                body.appendChild(row);
            });

            card.appendChild(body);
        }

        return card;
    }

    /* ── main init ─────────────────────────────────────────────── */
    function init() {
        const resultList = document.getElementById("result_list");
        if (!resultList) return;

        const tbodies = resultList.querySelectorAll("tbody");
        if (!tbodies.length) return;

        // Create grid container
        const grid = document.createElement("div");
        grid.className = "ll-card-grid";
        grid.id = "ll-card-grid";

        let cardCount = 0;
        tbodies.forEach((tbody) => {
            const card = buildCard(tbody);
            if (card) {
                grid.appendChild(card);
                cardCount++;
            }
        });

        if (!cardCount) return;

        // Insert grid after the result list
        resultList.parentNode.insertBefore(grid, resultList.nextSibling);

        // Add class to body for CSS targeting
        document.body.classList.add("ll-has-card-grid");
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();
