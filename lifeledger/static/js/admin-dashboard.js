(function () {
  function getVar(name, fallback) {
    const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return value || fallback;
  }

  function isRtl() {
    return document.documentElement.getAttribute("dir") === "rtl";
  }

  function buildPalette() {
    return {
      text: getVar("--dash-text", "#1f2937"),
      muted: getVar("--dash-muted", "#6b7280"),
      grid: getVar("--dash-grid", "#e5e7eb"),
      income: getVar("--dash-income", "#16a34a"),
      incomeSoft: getVar("--dash-income-soft", "rgba(22,163,74,0.22)"),
      expense: getVar("--dash-expense", "#dc2626"),
      expenseSoft: getVar("--dash-expense-soft", "rgba(220,38,38,0.22)"),
      net: getVar("--dash-net", "#2563eb"),
      netSoft: getVar("--dash-net-soft", "rgba(37,99,235,0.22)"),
    };
  }

  function donutPalette(base, soft) {
    return [base, soft, base, soft, base, soft];
  }

  window.initAdminDashboardCharts = function initAdminDashboardCharts(options) {
    const dataElement = document.getElementById("admin-dashboard-data");
    if (!dataElement || !window.Chart) {
      return;
    }

    const dashboard = JSON.parse(dataElement.textContent);

    const charts = [];

    function destroyCharts() {
      charts.forEach((chart) => chart.destroy());
      charts.length = 0;
    }

    function renderCharts() {
      destroyCharts();

      const palette = buildPalette();
      const rtl = isRtl();

      const sharedOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: rtl ? "left" : "right",
            labels: {
              color: palette.text,
              boxWidth: 14,
              usePointStyle: true,
              pointStyle: "rectRounded",
            },
          },
        },
      };

      const cashflowCtx = document.getElementById("cashflowChart");
      if (cashflowCtx) {
        charts.push(
          new Chart(cashflowCtx, {
            type: "bar",
            data: {
              labels: dashboard.cashflow.labels,
              datasets: [
                {
                  label: options.incomeLabel,
                  data: dashboard.cashflow.income,
                  backgroundColor: palette.incomeSoft,
                  borderColor: palette.income,
                  borderWidth: 1.5,
                  borderRadius: 8,
                },
                {
                  label: options.expenseLabel,
                  data: dashboard.cashflow.expense,
                  backgroundColor: palette.expenseSoft,
                  borderColor: palette.expense,
                  borderWidth: 1.5,
                  borderRadius: 8,
                },
              ],
            },
            options: {
              ...sharedOptions,
              scales: {
                x: {
                  grid: { color: palette.grid },
                  ticks: { color: palette.muted, maxRotation: 0, autoSkip: true },
                },
                y: {
                  grid: { color: palette.grid },
                  ticks: { color: palette.muted },
                },
              },
            },
          }),
        );
      }

      const incomeCtx = document.getElementById("incomeByCategoryChart");
      if (incomeCtx) {
        charts.push(
          new Chart(incomeCtx, {
            type: "doughnut",
            data: {
              labels: dashboard.income_by_category.labels,
              datasets: [
                {
                  data: dashboard.income_by_category.data,
                  backgroundColor: donutPalette(palette.income, palette.incomeSoft),
                  borderWidth: 0,
                },
              ],
            },
            options: {
              ...sharedOptions,
              cutout: "55%",
            },
          }),
        );
      }

      const expenseCtx = document.getElementById("expenseByCategoryChart");
      if (expenseCtx) {
        charts.push(
          new Chart(expenseCtx, {
            type: "doughnut",
            data: {
              labels: dashboard.expense_by_category.labels,
              datasets: [
                {
                  data: dashboard.expense_by_category.data,
                  backgroundColor: donutPalette(palette.expense, palette.expenseSoft),
                  borderWidth: 0,
                },
              ],
            },
            options: {
              ...sharedOptions,
              cutout: "55%",
            },
          }),
        );
      }
    }

    renderCharts();

    const observer = new MutationObserver(renderCharts);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["class", "data-theme", "dir", "lang"],
    });
  };
})();
