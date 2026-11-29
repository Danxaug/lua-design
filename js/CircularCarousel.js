// Circular Carousel - Vanilla JS Adaptation
// Basado en React Bits CircularCarousel

class CircularCarousel {
    constructor(container, items, options = {}) {
        this.container = container;
        this.items = items;
        this.options = {
            preset: 'cylinder',
            cardWidth: 220,
            aspectRatio: 1,
            gap: 25,
            autoplay: 'drift',
            speed: 14,
            direction: 'left',
            momentum: 0.6,
            snap: true,
            pauseOnHover: true,
            parallax: 0.3,
            stretch: 0.5,
            depthFade: 0.55,
            fadeColor: '#000000',
            cornerRadius: 12,
            ...options
        };
        
        this.angle = 0;
        this.velocity = 0;
        this.target = null;
        this.isDragging = false;
        this.lastX = 0;
        this.animationId = null;
        
        this.init();
    }
    
    init() {
        this.setupStyles();
        this.createCards();
        this.setupEvents();
        this.animate();
    }
    
    setupStyles() {
        this.container.style.position = 'relative';
        this.container.style.width = '100%';
        this.container.style.height = '100%';
        this.container.style.perspective = '1500px';
        this.container.style.overflow = 'hidden';
    }
    
    createCards() {
        this.cards = [];
        const count = this.items.length;
        const angleStep = 360 / count;
        const radius = this.calculateRadius();
        
        this.items.forEach((item, index) => {
            const card = document.createElement('div');
            card.className = 'carousel-card';
            card.style.position = 'absolute';
            card.style.width = `${this.options.cardWidth}px`;
            card.style.height = `${this.options.cardWidth / this.options.aspectRatio}px`;
            card.style.left = '50%';
            card.style.top = '50%';
            card.style.marginLeft = `-${this.options.cardWidth / 2}px`;
            card.style.marginTop = `-${this.options.cardWidth / this.options.aspectRatio / 2}px`;
            card.style.transformStyle = 'preserve-3d';
            card.style.borderRadius = `${this.options.cornerRadius}px`;
            card.style.overflow = 'hidden';
            card.style.boxShadow = '0 10px 30px rgba(0,0,0,0.2)';
            
            const img = document.createElement('img');
            img.src = item.src;
            img.alt = item.alt;
            img.style.width = '100%';
            img.style.height = '100%';
            img.style.objectFit = 'cover';
            
            card.appendChild(img);
            this.container.appendChild(card);
            this.cards.push({ element: card, angle: index * angleStep });
        });
    }
    
    calculateRadius() {
        const count = this.items.length;
        const cardSize = this.options.cardWidth + this.options.gap;
        return (cardSize * count) / (2 * Math.PI);
    }
    
    setupEvents() {
        // Mouse drag
        this.container.addEventListener('mousedown', (e) => this.startDrag(e));
        document.addEventListener('mousemove', (e) => this.drag(e));
        document.addEventListener('mouseup', () => this.endDrag());
        
        // Touch drag
        this.container.addEventListener('touchstart', (e) => this.startDrag(e.touches[0]));
        document.addEventListener('touchmove', (e) => this.drag(e.touches[0]));
        document.addEventListener('touchend', () => this.endDrag());
        
        // Hover pause
        if (this.options.pauseOnHover) {
            this.container.addEventListener('mouseenter', () => this.isPaused = true);
            this.container.addEventListener('mouseleave', () => this.isPaused = false);
        }
    }
    
    startDrag(e) {
        this.isDragging = true;
        this.lastX = e.clientX;
        this.velocity = 0;
    }
    
    drag(e) {
        if (!this.isDragging) return;
        const deltaX = e.clientX - this.lastX;
        this.angle += deltaX * 0.5;
        this.lastX = e.clientX;
        this.velocity = deltaX * 0.1;
    }
    
    endDrag() {
        this.isDragging = false;
    }
    
    animate() {
        if (!this.isDragging && !this.isPaused) {
            if (this.options.autoplay === 'drift') {
                const direction = this.options.direction === 'left' ? -1 : 1;
                this.velocity += (this.options.speed * direction - this.velocity) * 0.02;
            } else {
                this.velocity *= 0.95;
            }
            this.angle += this.velocity;
        }
        
        this.updateCards();
        this.animationId = requestAnimationFrame(() => this.animate());
    }
    
    updateCards() {
        const radius = this.calculateRadius();
        
        this.cards.forEach(card => {
            const totalAngle = card.angle + this.angle;
            const rad = (totalAngle * Math.PI) / 180;
            const x = Math.sin(rad) * radius;
            const z = Math.cos(rad) * radius - radius;
            const scale = (z + radius * 2) / (radius * 2);
            const opacity = Math.max(0.3, Math.min(1, scale));
            
            card.element.style.transform = `translate3d(${x}px, 0, ${z}px) scale(${scale})`;
            card.element.style.opacity = opacity;
            card.element.style.zIndex = Math.round(scale * 100);
        });
    }
    
    destroy() {
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
        }
    }
}

// Export for use
window.CircularCarousel = CircularCarousel;