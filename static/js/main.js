/**
 * Creative Lens - Main JavaScript File
 * Handles interactive features and UI enhancements
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize form validation
    initializeFormValidation();
    
    // Initialize image lazy loading
    initializeImageLazyLoading();
    
    // Initialize smooth scrolling
    initializeSmoothScrolling();
    
    // Initialize portfolio gallery
    initializePortfolioGallery();
    
    // Initialize booking form enhancements
    initializeBookingForm();
    
    // Initialize star rating functionality
    initializeStarRating();
    
    // Initialize search functionality
    initializeSearch();
    
    console.log('Creative Lens application initialized successfully');
});

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize form validation
 */
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
    
    // Real-time validation for specific fields
    const emailInputs = document.querySelectorAll('input[type="email"]');
    emailInputs.forEach(input => {
        input.addEventListener('blur', validateEmail);
    });
    
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        input.addEventListener('blur', validatePhone);
    });
}

/**
 * Validate email format
 */
function validateEmail(event) {
    const email = event.target.value;
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    
    if (email && !emailRegex.test(email)) {
        event.target.setCustomValidity('Please enter a valid email address');
        event.target.classList.add('is-invalid');
    } else {
        event.target.setCustomValidity('');
        event.target.classList.remove('is-invalid');
        if (email) event.target.classList.add('is-valid');
    }
}

/**
 * Validate phone format
 */
function validatePhone(event) {
    const phone = event.target.value;
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    
    if (phone && !phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''))) {
        event.target.setCustomValidity('Please enter a valid phone number');
        event.target.classList.add('is-invalid');
    } else {
        event.target.setCustomValidity('');
        event.target.classList.remove('is-invalid');
        if (phone) event.target.classList.add('is-valid');
    }
}

/**
 * Initialize image lazy loading
 */
function initializeImageLazyLoading() {
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        const images = document.querySelectorAll('img[data-src]');
        images.forEach(img => imageObserver.observe(img));
    }
}

/**
 * Initialize smooth scrolling for anchor links
 */
function initializeSmoothScrolling() {
    const anchors = document.querySelectorAll('a[href^="#"]');
    
    anchors.forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Initialize portfolio gallery with lightbox functionality
 */
function initializePortfolioGallery() {
    const portfolioItems = document.querySelectorAll('.portfolio-item img');
    
    portfolioItems.forEach(item => {
        item.addEventListener('click', function() {
            openLightbox(this.src, this.alt);
        });
        
        // Add cursor pointer style
        item.style.cursor = 'pointer';
    });
}

/**
 * Open lightbox for image viewing
 */
function openLightbox(src, alt) {
    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox';
    lightbox.innerHTML = `
        <div class="lightbox-content">
            <img src="${src}" alt="${alt}" class="lightbox-image">
            <button class="lightbox-close" onclick="closeLightbox()">&times;</button>
        </div>
    `;
    
    // Add lightbox styles
    lightbox.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.9);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 9999;
        opacity: 0;
        transition: opacity 0.3s ease;
    `;
    
    const content = lightbox.querySelector('.lightbox-content');
    content.style.cssText = `
        position: relative;
        max-width: 90%;
        max-height: 90%;
    `;
    
    const image = lightbox.querySelector('.lightbox-image');
    image.style.cssText = `
        max-width: 100%;
        max-height: 100%;
        object-fit: contain;
    `;
    
    const closeBtn = lightbox.querySelector('.lightbox-close');
    closeBtn.style.cssText = `
        position: absolute;
        top: -40px;
        right: 0;
        background: none;
        border: none;
        color: white;
        font-size: 30px;
        cursor: pointer;
        width: 40px;
        height: 40px;
    `;
    
    document.body.appendChild(lightbox);
    
    // Fade in effect
    setTimeout(() => {
        lightbox.style.opacity = '1';
    }, 10);
    
    // Close on click outside
    lightbox.addEventListener('click', function(e) {
        if (e.target === lightbox) {
            closeLightbox();
        }
    });
    
    // Close on escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeLightbox();
        }
    });
    
    // Make closeLightbox globally accessible
    window.closeLightbox = function() {
        lightbox.style.opacity = '0';
        setTimeout(() => {
            if (lightbox.parentNode) {
                lightbox.parentNode.removeChild(lightbox);
            }
        }, 300);
    };
}

/**
 * Initialize booking form enhancements
 */
function initializeBookingForm() {
    const eventDateInput = document.getElementById('event_date');
    const startTimeInput = document.getElementById('start_time');
    const endTimeInput = document.getElementById('end_time');
    const estimatedCostInput = document.getElementById('estimated_cost');
    
    // Set minimum date to tomorrow
    if (eventDateInput) {
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        eventDateInput.min = tomorrow.toISOString().split('T')[0];
    }
    
    // Validate time inputs
    if (startTimeInput && endTimeInput) {
        function validateTimes() {
            if (startTimeInput.value && endTimeInput.value) {
                if (endTimeInput.value <= startTimeInput.value) {
                    endTimeInput.setCustomValidity('End time must be after start time');
                    endTimeInput.classList.add('is-invalid');
                } else {
                    endTimeInput.setCustomValidity('');
                    endTimeInput.classList.remove('is-invalid');
                    endTimeInput.classList.add('is-valid');
                }
            }
        }
        
        startTimeInput.addEventListener('change', validateTimes);
        endTimeInput.addEventListener('change', validateTimes);
    }
    
    // Calculate estimated duration and cost
    if (startTimeInput && endTimeInput && estimatedCostInput) {
        function calculateDuration() {
            if (startTimeInput.value && endTimeInput.value) {
                const start = new Date(`2000-01-01T${startTimeInput.value}`);
                const end = new Date(`2000-01-01T${endTimeInput.value}`);
                
                if (end > start) {
                    const durationHours = (end - start) / (1000 * 60 * 60);
                    
                    // Show duration info
                    let durationInfo = document.getElementById('duration-info');
                    if (!durationInfo) {
                        durationInfo = document.createElement('small');
                        durationInfo.id = 'duration-info';
                        durationInfo.className = 'text-muted d-block mt-1';
                        endTimeInput.parentNode.appendChild(durationInfo);
                    }
                    
                    durationInfo.textContent = `Duration: ${durationHours.toFixed(1)} hours`;
                }
            }
        }
        
        startTimeInput.addEventListener('change', calculateDuration);
        endTimeInput.addEventListener('change', calculateDuration);
    }
}

/**
 * Initialize star rating functionality
 */
function initializeStarRating() {
    const ratingInputs = document.querySelectorAll('.rating-input');
    
    ratingInputs.forEach(ratingInput => {
        const stars = ratingInput.querySelectorAll('.star-label');
        const radioInputs = ratingInput.querySelectorAll('input[type="radio"]');
        
        stars.forEach((star, index) => {
            star.addEventListener('mouseenter', function() {
                highlightStars(stars, 4 - index);
            });
            
            star.addEventListener('mouseleave', function() {
                const checkedInput = ratingInput.querySelector('input[type="radio"]:checked');
                if (checkedInput) {
                    highlightStars(stars, 5 - parseInt(checkedInput.value));
                } else {
                    highlightStars(stars, 0);
                }
            });
        });
        
        radioInputs.forEach(input => {
            input.addEventListener('change', function() {
                highlightStars(stars, 5 - parseInt(this.value));
            });
        });
    });
}

/**
 * Highlight stars for rating
 */
function highlightStars(stars, count) {
    stars.forEach((star, index) => {
        if (index < count) {
            star.style.color = '#ffc107';
        } else {
            star.style.color = '#6c757d';
        }
    });
}

/**
 * Initialize search functionality
 */
function initializeSearch() {
    const searchInputs = document.querySelectorAll('input[type="search"]');
    
    searchInputs.forEach(input => {
        let searchTimeout;
        
        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                performSearch(this.value, this.dataset.searchTarget);
            }, 300);
        });
    });
}

/**
 * Perform search on target elements
 */
function performSearch(query, target) {
    if (!target) return;
    
    const targetElements = document.querySelectorAll(target);
    const searchQuery = query.toLowerCase().trim();
    
    targetElements.forEach(element => {
        const searchableText = element.textContent.toLowerCase();
        
        if (searchQuery === '' || searchableText.includes(searchQuery)) {
            element.style.display = '';
            element.classList.remove('search-hidden');
        } else {
            element.style.display = 'none';
            element.classList.add('search-hidden');
        }
    });
    
    // Show "no results" message if needed
    const visibleElements = Array.from(targetElements).filter(el => !el.classList.contains('search-hidden'));
    
    let noResultsMsg = document.querySelector('.no-search-results');
    if (visibleElements.length === 0 && searchQuery !== '') {
        if (!noResultsMsg) {
            noResultsMsg = document.createElement('div');
            noResultsMsg.className = 'no-search-results text-center py-4';
            noResultsMsg.innerHTML = '<p class="text-muted">No results found for your search.</p>';
            
            const container = targetElements[0]?.parentNode;
            if (container) {
                container.appendChild(noResultsMsg);
            }
        }
        noResultsMsg.style.display = 'block';
    } else if (noResultsMsg) {
        noResultsMsg.style.display = 'none';
    }
}

/**
 * Utility function to format currency
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

/**
 * Utility function to format date
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(date);
}

/**
 * Show loading state on buttons
 */
function showButtonLoading(button, loadingText = 'Loading...') {
    const originalText = button.textContent;
    button.disabled = true;
    button.textContent = loadingText;
    
    // Store original text for restoration
    button.dataset.originalText = originalText;
}

/**
 * Hide loading state on buttons
 */
function hideButtonLoading(button) {
    button.disabled = false;
    button.textContent = button.dataset.originalText || 'Submit';
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    // Create toast container if it doesn't exist
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove toast element after it's hidden
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

/**
 * Debounce utility function
 */
function debounce(func, wait, immediate) {
    let timeout;
    return function executedFunction() {
        const context = this;
        const args = arguments;
        
        const later = function() {
            timeout = null;
            if (!immediate) func.apply(context, args);
        };
        
        const callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        
        if (callNow) func.apply(context, args);
    };
}

// Make utility functions globally available
window.Creative = {
    formatCurrency,
    formatDate,
    showButtonLoading,
    hideButtonLoading,
    showToast,
    debounce
};
