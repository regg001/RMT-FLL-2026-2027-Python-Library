"use strict";

const profileCarousel = document.getElementById('carouselProfiles');
if (profileCarousel) {
  new bootstrap.Carousel(profileCarousel, {
    interval: false, // Prevents auto-sliding
    touch: true, // Enables immediate touch response
  });

  const equalizeProfileCards = () => {
    const items = profileCarousel.querySelectorAll('.carousel-item');
    const cards = profileCarousel.querySelectorAll('.card');
    let maxHeight = 0;

    //Reset heights so they can recalculate cleanly on resize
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

        item.style.display = 'block';
        item.style.position = 'absolute';
        item.style.visibility = 'hidden';

        maxHeight = Math.max(maxHeight, card.offsetHeight);

        item.style.display = prevDisplay;
        item.style.position = prevPosition;
        item.style.visibility = prevVisibility;
      }
    });

    cards.forEach(card => (card.style.minHeight = `${maxHeight}px`));
  };

  window.addEventListener('load', equalizeProfileCards);
  window.addEventListener('resize', equalizeProfileCards);
  document.fonts?.ready.then(equalizeProfileCards);
  equalizeProfileCards();
}