document.addEventListener('DOMContentLoaded', () => {
    const bot = document.querySelector('.cursor-bot');
    const widget = document.querySelector('.chatbot-widget');
    const toggle = document.querySelector('.chatbot-toggle');
    const panel = document.querySelector('.chatbot-panel');
    const closeButton = document.querySelector('.chatbot-close');
    const pupils = document.querySelectorAll('.bot-pupil');

    if (!bot || !widget || !toggle || !panel || !closeButton) {
        return;
    }

    let pointerX = 0;
    let pointerY = 0;
    let frameRequested = false;

    const moveEyes = () => {
        const botBounds = bot.getBoundingClientRect();
        const botCenterX = botBounds.left + botBounds.width / 2;
        const botCenterY = botBounds.top + botBounds.height / 2;
        const eyeX = Math.max(-3, Math.min(3, (pointerX - botCenterX) / 12));
        const eyeY = Math.max(-2, Math.min(2, (pointerY - botCenterY) / 16));
        pupils.forEach((pupil) => {
            pupil.style.transform = `translate(${eyeX}px, ${eyeY}px)`;
        });
        frameRequested = false;
    };

    window.addEventListener('pointermove', (event) => {
        if (event.pointerType === 'touch' || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            return;
        }
        pointerX = event.clientX;
        pointerY = event.clientY;
        if (!frameRequested) {
            frameRequested = true;
            window.requestAnimationFrame(moveEyes);
        }
    }, { passive: true });

    const setPanelOpen = (open, restoreFocus = true) => {
        panel.hidden = !open;
        toggle.setAttribute('aria-expanded', String(open));
        if (open) {
            closeButton.focus();
        } else if (restoreFocus) {
            toggle.focus();
        }
    };

    toggle.addEventListener('click', () => {
        setPanelOpen(panel.hidden);
    });
    closeButton.addEventListener('click', () => {
        setPanelOpen(false);
    });
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && !panel.hidden) {
            setPanelOpen(false);
        }
    });
    document.addEventListener('click', (event) => {
        if (!panel.hidden && !widget.contains(event.target)) {
            setPanelOpen(false, false);
        }
    });
});
