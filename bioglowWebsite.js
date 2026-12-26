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
  INITIALIZE COMPONENTS
-----------------------------------------------------------*/
initNavbarDropdowns();
initAnchorScroll();
initCarousel();