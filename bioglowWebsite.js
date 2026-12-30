"use strict";

/*-----------------------------------------------------------
  NAVBAR DROPDOWN HOVER / CLICK HANDLER (Applies to all Navbar dropdowns)
-----------------------------------------------------------*/
const initNavbarDropdowns = () => {
  const dropdownToggles = document.querySelectorAll('.navbar .dropdown-toggle');

  dropdownToggles.forEach(toggle => {
    toggle.addEventListener('click', (e) => {
      if (window.innerWidth >= 768) {
        e.stopImmediatePropagation();

        const targetHref = toggle.getAttribute('href');
        if (targetHref && targetHref !== '#') {
          window.location.href = targetHref;
        }
      }
    }, true);
  });
};

/*-----------------------------------------------------------
ANCHOR SCROLL FIX (Prevents overshoot due to navbar)
-----------------------------------------------------------*/
const initAnchorScroll = () => {
  const nav = document.getElementById('mainNav');
  const drawer = document.getElementById('navbarTopDrawer');

  drawer.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener('click', (e) => {
      const targetId = link.getAttribute('href');
      if (!targetId || targetId === '#') return;

      const targetEl = document.querySelector(targetId);
      if (!targetEl) return;

      e.preventDefault();
      e.stopImmediatePropagation();

      const scrollToTarget = () => {
        const navHeight = nav ? nav.offsetHeight : 0;
        const extraGap = window.innerWidth >= 768 ? 32 : 16;
        const targetY = targetEl.getBoundingClientRect().top + window.scrollY - navHeight - extraGap;

        window.scrollTo({
          top: targetY,
          behavior: 'smooth',
        });
      };

      //Only intercept whe the mobile drawer is expanded
      if (drawer && window.innerWidth < 768 && drawer.classList.contains('show')) {
        const bsCollapse = bootstrap.Collapse.getOrCreateInstance(drawer);
        drawer.addEventListener('hidden.bs.collapse', scrollToTarget, { once: true });
        bsCollapse.hide();
      } else {
        scrollToTarget();
      }
    }, true);
  });
};

/*-----------------------------------------------------------
SCROLLSPY CROSS-PAGE HANDLER
-----------------------------------------------------------*/
const initPageNavigation = () => {
  const currentPage = window.location.pathname.split('/').pop();
  const sectionLinks = document.querySelectorAll('[data-team-section]');

  sectionLinks.forEach(link => {
    const sectionId = link.dataset.teamSection;

    if (currentPage === 'teamProfile.html') {
      link.setAttribute('href', `#${sectionId}`);
    } else {
      link.setAttribute('href', `teamProfile.html#${sectionId}`);
    }
  });

  const scrollToHash = () => {
    if (!window.location.hash) return;

    const target = document.querySelector(window.location.hash);
    if (!target) return;

    const scroll = () => {
      const nav = document.getElementById('mainNav');
      const navHeight = nav ? nav.offsetHeight : 0;
      const extraGap = window.innerWidth >= 768 ? 32 : 16;
      const targetY = 
        target.getBoundingClientRect().top +
        window.scrollY -
        navHeight -
        extraGap;

      window.scrollTo({ top: targetY, beavior: 'auto'});
    };

    requestAnimationFrame(() => {
      requestAnimationFrame(scroll);
    });
  };

  window.addEventListener('hashchange', scrollToHash);
  window.addEventListener('load', scrollToHash);

  if(document.readyState === 'complete') {
    scrollToHash()
  }
};

/*-----------------------------------------------------------
ACTIVE PAGE HANDLER
-----------------------------------------------------------*/
const setActivePageNavigation = () => {
  const currentPage = window.location.pathname.split('/').pop();

  document.querySelectorAll('#mainNav .nav-link').forEach(link => {
    link.classList.remove('active');
  });

  const teamLink = document.querySelector(
    '#mainNav a[href="teamProfile.html"], #mainNav a[href="#"]'
  );

  if (currentPage === 'teamProfile.html' && teamLink) {
    teamLink.classList.add('active');
  }
};
/*-----------------------------------------------------------
  EQUALIZED CAROUSEL HANDLER (Applies to all listed carousel IDs)
-----------------------------------------------------------*/
const initCarousel = () => {
  ['carouselProfiles', 'carouselOutreach', 'carouselAccomplishments'].forEach(id => {
    const carousel = document.getElementById(id);
    if (!carousel) return;
    new bootstrap.Carousel(carousel, {
      interval: false,
      touch: true,
    });
  });
};

/*-----------------------------------------------------------
GOOGLE SHEETS EMBED HANDLER (crops sheets)
-----------------------------------------------------------*/
const initGoogleSheets = () => {
  const sheetContainers = document.querySelectorAll("[data-sheet-csv]");

  sheetContainers.forEach(container => {
    const csvUrl = container.getAttribute("data-sheet-csv");
    const maxRows = container.getAttribute("data-max-rows");
    const maxCols = container.getAttribute("data-max-cols");

    // Parse comma-separated cell lists into Sets for instant lookup
    const parseCells = (attr) => new Set(
      (container.getAttribute(attr) || "")
        .split(",")
        .map(c => c.trim().toUpperCase())
        .filter(Boolean)
    );

    const yellowCells = parseCells("data-yellow-cells");
    const greenCells = parseCells("data-green-cells");
    const redCells = parseCells("data-red-cells");
    const orangeCells = parseCells("data-orange-cells");
    const headerCells = parseCells("data-header-cells");

    fetch(csvUrl)
      .then(response => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.text();
      })
      .then(csvText => {
        let rows = csvText.trim().split(/\r?\n/).map(row =>
          row.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/).map(cell => cell.replace(/^"|"$/g, ""))
        );

        if (maxRows) rows = rows.slice(0, parseInt(maxRows, 10));
        if (maxCols) rows = rows.map(row => row.slice(0, parseInt(maxCols, 10)));

        let html = "<table>";
        rows.forEach((row, rowIndex) => {
          const tag = rowIndex === 0 ? "th" : "td";
          html += "<tr>";
          row.forEach((cell, colIndex) => {
            const cellId = `${String.fromCharCode(65 + colIndex)}${rowIndex + 1}`;
            const classes = [];
            if (yellowCells.has(cellId)) classes.push("cell-yellow");
            if (greenCells.has(cellId)) classes.push("cell-green");
            if (redCells.has(cellId)) classes.push("cell-red");
            if (orangeCells.has(cellId)) classes.push("cell-orange");
            if (headerCells.has(cellId)) classes.push("cell-header");
            

            const classAttr = classes.length ? ` class="${classes.join(" ")}"` : "";
            html += `<${tag} data-cell="${cellId}"${classAttr}>${cell}</${tag}>`;
          });
          html += "</tr>";
        });
        html += "</table>";

        container.innerHTML = html;
      })
      .catch(err => {
        container.innerHTML = "<p>Unable to load spreadsheet data.</p>";
        console.error("Google Sheet load error:", err);
      });
  });
};

/*-----------------------------------------------------------
  INITIALIZE COMPONENTS
-----------------------------------------------------------*/
initNavbarDropdowns();
initAnchorScroll();
initCarousel();
initGoogleSheets();
initPageNavigation();