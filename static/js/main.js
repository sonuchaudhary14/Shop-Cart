// Main JavaScript for ShopCart

// Global toast notification system
window.showToast = function(message, type = 'info') {
    // Create toast container if it doesn't exist
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container';
        document.body.appendChild(toastContainer);
    }

    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');

    // Get icon and title based on type
    let icon = 'info-circle';
    let title = 'Information';
    let iconBg = 'bg-info';
    
    switch (type) {
        case 'success':
            icon = 'check-circle';
            title = 'Success';
            iconBg = 'bg-success';
            break;
        case 'error':
            icon = 'exclamation-circle';
            title = 'Error';
            iconBg = 'bg-danger';
            break;
        case 'warning':
            icon = 'exclamation-triangle';
            title = 'Warning';
            iconBg = 'bg-warning';
            break;
        case 'info':
            icon = 'info-circle';
            title = 'Information';
            iconBg = 'bg-info';
            break;
    }

    toast.innerHTML = `
        <div class="toast-header">
            <div class="d-flex align-items-center">
                <div class="toast-icon ${iconBg}">
                    <i class="fas fa-${icon}"></i>
                </div>
                <strong class="ms-2 fw-bold">${title}</strong>
            </div>
            <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close">
                <i class="fas fa-times"></i>
            </button>
        </div>
        <div class="toast-body fw-semibold">
            ${message}
        </div>
    `;

    // Add to container
    toastContainer.appendChild(toast);

    // Initialize Bootstrap toast
    const bsToast = new bootstrap.Toast(toast, {
        autohide: true,
        delay: 4000
    });

    // Show toast with animation
    setTimeout(() => {
        toast.classList.add('show');
        bsToast.show();
    }, 100);

    // Remove toast element after it's hidden
    toast.addEventListener('hidden.bs.toast', function() {
        toast.classList.remove('show');
        setTimeout(() => {
            toast.remove();
        }, 300);
    });

    // Auto-hide after delay
    setTimeout(() => {
        if (toast.parentNode) {
            bsToast.hide();
        }
    }, 4000);
};

$(document).ready(function() {
    // CSRF Token setup for AJAX requests
    function getCSRFToken() {
        // First try to get from cookie
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        
        // If not in cookie, try to get from hidden input
        if (!cookieValue) {
            const csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
            if (csrfInput) {
                cookieValue = csrfInput.value;
            }
        }
        
        return cookieValue;
    }

    // Setup CSRF token for all AJAX requests
    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!(/^http:.*/.test(settings.url) || /^https:.*/.test(settings.url))) {
                const token = getCSRFToken();
                if (token) {
                    xhr.setRequestHeader("X-CSRFToken", token);
                } else {
                    console.error('CSRF token not found!');
                }
            }
        }
    });

    // Search functionality
    let searchTimeout;
    $('#searchInput').on('input', function() {
        clearTimeout(searchTimeout);
        const query = $(this).val();
        
        if (query.length >= 2) {
            searchTimeout = setTimeout(function() {
                performSearch(query);
            }, 300);
        } else {
            hideSearchResults();
        }
    });

    function performSearch(query) {
        $.ajax({
            url: '/search-products/',
            method: 'GET',
            data: { q: query },
            success: function(response) {
                displaySearchResults(response.products);
            },
            error: function() {
                console.error('Search failed');
            }
        });
    }

    function displaySearchResults(products) {
        let resultsHtml = '';
        
        if (products.length > 0) {
            resultsHtml = '<div class="dropdown-menu show" id="searchResults">';
            products.forEach(function(product) {
                resultsHtml += `
                    <a class="dropdown-item" href="${product.url}">
                        <div class="d-flex align-items-center">
                            <img src="${product.image}" alt="${product.name}" class="me-3" style="width: 40px; height: 40px; object-fit: cover;">
                            <div>
                                <div class="fw-bold">${product.name}</div>
                                <div class="text-muted">Rs. ${product.price}</div>
                            </div>
                        </div>
                    </a>
                `;
            });
            resultsHtml += '</div>';
        } else {
            resultsHtml = '<div class="dropdown-menu show" id="searchResults"><div class="dropdown-item text-muted">No products found</div></div>';
        }
        
        // Remove existing results and add new ones
        $('#searchResults').remove();
        $('#searchInput').parent().append(resultsHtml);
    }

    function hideSearchResults() {
        $('#searchResults').remove();
    }

    // Hide search results when clicking outside
    $(document).on('click', function(e) {
        if (!$(e.target).closest('#searchInput, #searchResults').length) {
            hideSearchResults();
        }
    });

    // Enhanced Add to cart functionality with better visibility
    $(document).on('click', '.add-to-cart-btn', function() {
        const productId = $(this).data('product-id');
        const button = $(this);
        const originalText = button.html();
        const originalClasses = button.attr('class');
        
        // Show loading state with enhanced visibility
        button.prop('disabled', true)
              .removeClass('btn-primary btn-success btn-danger')
              .addClass('btn-secondary')
              .html('<div class="loading-spinner me-2"></div>Adding...');
        
        $.ajax({
            url: '/add-to-cart/',
            method: 'POST',
            data: JSON.stringify({
                product_id: productId,
                quantity: 1
            }),
            contentType: 'application/json',
            success: function(response) {
                if (response.success) {
                    // Update cart badge with enhanced animation
                    const cartBadge = $('#cartBadge');
                    cartBadge.text(response.cart_total_items);
                    cartBadge.addClass('animate');
                    
                    // Enhanced cart badge animation
                    cartBadge.css({
                        'transform': 'scale(1.5)',
                        'background': 'linear-gradient(135deg, #28a745 0%, #20c997 100%)'
                    });
                    
                    setTimeout(function() {
                        cartBadge.removeClass('animate');
                        cartBadge.css({
                            'transform': 'scale(1)',
                            'background': 'linear-gradient(135deg, #dc3545 0%, #c82333 100%)'
                        });
                    }, 800);
                    
                    // Show success state with enhanced visibility
                    button.removeClass('btn-secondary')
                          .addClass('btn-success')
                          .html('<i class="fas fa-check me-2"></i>Added to Cart!');
                    
                    // Enhanced success animation
                    button.css({
                        'transform': 'scale(1.05)',
                        'box-shadow': '0 8px 25px rgba(40, 167, 69, 0.3)'
                    });
                    
                    // Show enhanced toast notification
                    showToast('✅ Product added to cart successfully!', 'success');
                    
                    setTimeout(function() {
                        button.removeClass('btn-success')
                              .addClass('btn-primary')
                              .html(originalText)
                              .prop('disabled', false)
                              .css({
                                  'transform': 'scale(1)',
                                  'box-shadow': 'var(--shadow-sm)'
                              });
                    }, 2500);
                } else {
                    // Handle error response with enhanced visibility
                    button.prop('disabled', false)
                          .removeClass('btn-secondary')
                          .addClass('btn-primary')
                          .html(originalText);
                    showToast('❌ ' + (response.message || 'Error adding product to cart'), 'error');
                }
            },
            error: function(xhr, status, error) {
                console.error('Add to cart error:', xhr.responseText);
                button.prop('disabled', false)
                      .removeClass('btn-secondary')
                      .addClass('btn-primary')
                      .html(originalText);
                
                if (xhr.status === 403) {
                    showToast('⚠️ Please refresh the page and try again', 'warning');
                } else {
                    showToast('❌ Error adding product to cart. Please try again.', 'error');
                }
            }
        });
    });

    // Smooth scrolling for anchor links
    $('a[href^="#"]').on('click', function(e) {
        e.preventDefault();
        const target = $(this.getAttribute('href'));
        if (target.length) {
            $('html, body').animate({
                scrollTop: target.offset().top - 80
            }, 800);
        }
    });

    // Lazy loading for images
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

        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    }

    // Product image zoom on hover
    $('.product-card').hover(
        function() {
            $(this).find('.card-img-top').addClass('zoomed');
        },
        function() {
            $(this).find('.card-img-top').removeClass('zoomed');
        }
    );

    // Quantity input validation
    $('.quantity-input').on('input', function() {
        let value = parseInt($(this).val());
        const min = parseInt($(this).attr('min')) || 1;
        const max = parseInt($(this).attr('max')) || 99;
        
        if (isNaN(value) || value < min) {
            $(this).val(min);
        } else if (value > max) {
            $(this).val(max);
        }
    });

    // Form validation
    $('form').on('submit', function() {
        const requiredFields = $(this).find('[required]');
        let isValid = true;
        
        requiredFields.each(function() {
            if (!$(this).val().trim()) {
                $(this).addClass('is-invalid');
                isValid = false;
            } else {
                $(this).removeClass('is-invalid');
            }
        });
        
        if (!isValid) {
            showToast('Please fill in all required fields', 'error');
            return false;
        }
    });

    // Remove invalid class on input
    $('input, select, textarea').on('input change', function() {
        if ($(this).val().trim()) {
            $(this).removeClass('is-invalid');
        }
    });

    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Back to top button
    const backToTopBtn = $('<button class="btn btn-primary position-fixed" style="bottom: 20px; right: 20px; z-index: 1000; display: none;"><i class="fas fa-arrow-up"></i></button>');
    $('body').append(backToTopBtn);

    $(window).scroll(function() {
        if ($(this).scrollTop() > 300) {
            backToTopBtn.fadeIn();
        } else {
            backToTopBtn.fadeOut();
        }
    });

    backToTopBtn.click(function() {
        $('html, body').animate({scrollTop: 0}, 800);
    });

    // Mobile menu toggle
    $('.navbar-toggler').on('click', function() {
        $(this).toggleClass('active');
    });

    // Initialize cart badge
    updateCartBadge();

    function updateCartBadge() {
        $.ajax({
            url: '/cart-count/',
            method: 'GET',
            success: function(response) {
                $('#cartBadge').text(response.count);
            },
            error: function() {
                // If cart count fails, set to 0
                $('#cartBadge').text('0');
            }
        });
    }
});

// Utility functions
function formatPrice(price) {
    return 'Rs. ' + parseFloat(price).toFixed(2);
}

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

// Export functions for use in other scripts
window.ShopCart = {
    formatPrice: formatPrice,
    debounce: debounce
}; 