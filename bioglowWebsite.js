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
const initEqualizedCarousel = (carouselId) => {
  const carousel = document.getElementById(carouselId);
  if (!carousel) return;

  // 1. Initialize Bootstrap carousel (no auto-slide + responsive touch)
  new bootstrap.Carousel(carousel, {
    interval: false,
    touch: true,
  });

  // 2. Equalize slide/card heights to the tallest item
  const equalizeCards = () => {
    const items = carousel.querySelectorAll('.carousel-item');
    const cards = carousel.querySelectorAll('.card');
    if (!cards.length) return;

    let maxHeight = 0;

    //Reset min-heights so cards can shrink
    cards.forEach(card => (card.style.minHeight = ''));

    items.forEach(item => {
      const card = item.querySelector('.card');
      if (!card) return;

      if (item.classList.contains('active')) {
        maxHeight = Math.max(maxHeight, card.offsetHeight);
      } else {
        //Temporary render off-screen to measure true height
        const prevDisplay = item.style.display;
        const prevPosition = item.style.position;
        const prevVisibility = item.style.visibility;
        const prevWidth = item.style.width;

        item.style.display = 'block';
        item.style.position = 'absolute';
        item.style.visibility = 'hidden';
        item.style.width = '100%';

        maxHeight = Math.max(maxHeight, card.offsetHeight);

        item.style.display = prevDisplay;
        item.style.position = prevPosition;
        item.style.visibility = prevVisibility;
        item.style.width = prevWidth
      }
    });

    if (maxHeight > 0) {
      cards.forEach(card => (card.style.minHeight = `${maxHeight}px`));
    }
  };

  // Recalculate when container resizes
  const resizeObserver = new ResizeObserver(equalizeCards);
  resizeObserver.observe(carousel);

  carousel.querySelectorAll('img').forEach(img => {
    if (!img.complete) {
      img.addEventListener('load', equalizeCards, { once: true });
    }
  });

  window.addEventListener('load', equalizeCards);
  document.fonts?.ready.then(equalizeCards);
  equalizeCards();
};

/*-----------------------------------------------------------
  INITIALIZE COMPONENTS
-----------------------------------------------------------*/
initNavbarDropdowns();
initAnchorScroll();
['carouselProfiles', 'sharingOutreach'].forEach(initEqualizedCarousel);
