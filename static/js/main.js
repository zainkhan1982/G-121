// Main JavaScript for MediBook Application

$(document).ready(function () {
  // Initialize tooltips
  var tooltipTriggerList = [].slice.call(
    document.querySelectorAll('[data-bs-toggle="tooltip"]')
  );
  var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
  });

  // Initialize popovers
  var popoverTriggerList = [].slice.call(
    document.querySelectorAll('[data-bs-toggle="popover"]')
  );
  var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
    return new bootstrap.Popover(popoverTriggerEl);
  });

  // Auto-hide alerts after 5 seconds
  $(".alert:not(.alert-permanent)").each(function () {
    var alert = $(this);
    setTimeout(function () {
      alert.fadeOut("slow");
    }, 5000);
  });

  // Smooth scrolling for anchor links
  $('a[href^="#"]').on("click", function (event) {
    var target = $(this.getAttribute("href"));
    if (target.length) {
      event.preventDefault();
      $("html, body")
        .stop()
        .animate(
          {
            scrollTop: target.offset().top - 100,
          },
          1000
        );
    }
  });

  // Form validation enhancement
  $("form").each(function () {
    var form = $(this);

    // Real-time validation
    form
      .find("input[required], select[required], textarea[required]")
      .on("blur", function () {
        validateField($(this));
      });

    // Submit validation
    form.on("submit", function (e) {
      var isValid = true;
      form
        .find("input[required], select[required], textarea[required]")
        .each(function () {
          if (!validateField($(this))) {
            isValid = false;
          }
        });

      if (!isValid) {
        e.preventDefault();
        showAlert("Please correct the errors before submitting.", "danger");
      }
    });
  });

  // Load notifications
  loadNotifications();

  // Refresh notifications every 30 seconds
  setInterval(loadNotifications, 30000);

  // Search functionality enhancement
  if ($("#searchForm").length) {
    setupSearch();
  }

  // Appointment status updates
  $(".status-update-btn").on("click", function () {
    updateAppointmentStatus($(this));
  });

  // Date picker restrictions
  setupDatePickers();

  // Loading state management
  setupLoadingStates();
});

// Field validation function
function validateField(field) {
  var value = field.val().trim();
  var fieldType = field.attr("type");
  var isValid = true;
  var message = "";

  // Remove existing validation classes
  field.removeClass("is-valid is-invalid");
  field.siblings(".invalid-feedback, .valid-feedback").remove();

  // Required field check
  if (field.prop("required") && !value) {
    isValid = false;
    message = "This field is required.";
  }

  // Email validation
  if (fieldType === "email" && value) {
    var emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(value)) {
      isValid = false;
      message = "Please enter a valid email address.";
    }
  }

  // Phone validation
  if (field.attr("name") === "phone" && value) {
    var phoneRegex = /^[\+\-\s\(\)\d]+$/;
    if (!phoneRegex.test(value)) {
      isValid = false;
      message = "Please enter a valid phone number.";
    }
  }

  // Password validation
  if (fieldType === "password" && value) {
    if (value.length < 6) {
      isValid = false;
      message = "Password must be at least 6 characters long.";
    }
  }

  // Password confirmation
  if (field.attr("name") === "confirm_password" && value) {
    var password = $('input[name="password"]').val();
    if (value !== password) {
      isValid = false;
      message = "Passwords do not match.";
    }
  }

  // Apply validation styles
  if (isValid) {
    field.addClass("is-valid");
    if (message) {
      field.after('<div class="valid-feedback">' + message + "</div>");
    }
  } else {
    field.addClass("is-invalid");
    field.after('<div class="invalid-feedback">' + message + "</div>");
  }

  return isValid;
}

// Show alert function
function showAlert(message, type = "info", duration = 5000) {
  var alertHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            <i class="fas fa-${getAlertIcon(type)} me-2"></i>${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

  // Add to top of main content
  var container = $(".container").first();
  if (container.length) {
    container.prepend(alertHtml);
  } else {
    $("main").prepend('<div class="container">' + alertHtml + "</div>");
  }

  // Auto-hide after duration
  if (duration > 0) {
    setTimeout(function () {
      $(".alert").first().fadeOut("slow");
    }, duration);
  }
}

// Get alert icon based on type
function getAlertIcon(type) {
  switch (type) {
    case "success":
      return "check-circle";
    case "danger":
      return "exclamation-circle";
    case "warning":
      return "exclamation-triangle";
    case "info":
      return "info-circle";
    default:
      return "info-circle";
  }
}

// Load notifications
function loadNotifications() {
  if (!$("#notificationDropdown").length) return;

  $.get("/api/notifications/unread")
    .done(function (data) {
      updateNotificationBadge(data.count);
      updateNotificationMenu(data.notifications);
    })
    .fail(function () {
      console.log("Failed to load notifications");
    });
}

// Update notification badge
function updateNotificationBadge(count) {
  var badge = $("#notificationCount");
  if (count > 0) {
    badge.text(count > 99 ? "99+" : count).show();
  } else {
    badge.hide();
  }
}

// Update notification menu
function updateNotificationMenu(notifications) {
  var menu = $("#notificationMenu");
  var header = menu.find(".dropdown-header").parent();
  var divider = menu.find(".dropdown-divider").parent();
  var viewAll = menu.find('a[href*="notifications"]').parent();

  // Clear existing notifications
  menu.find("li").not(header).not(divider).not(viewAll).remove();

  if (notifications && notifications.length > 0) {
    notifications.slice(0, 5).forEach(function (notification) {
      var item = $(`
                <li>
                    <a class="dropdown-item notification-item" href="#" data-notification-id="${
                      notification.id
                    }">
                        <div class="d-flex align-items-start">
                            <i class="fas fa-${getNotificationIcon(
                              notification.type
                            )} text-${notification.type} me-2 mt-1"></i>
                            <div class="flex-grow-1">
                                <h6 class="mb-1 small">${
                                  notification.title
                                }</h6>
                                <p class="mb-1 small text-muted">${truncateText(
                                  notification.message,
                                  60
                                )}</p>
                                <small class="text-muted">${formatDate(
                                  notification.created_at
                                )}</small>
                            </div>
                        </div>
                    </a>
                </li>
            `);
      divider.before(item);
    });
  } else {
    var noNotifications = $(`
            <li>
                <div class="dropdown-item text-center text-muted">
                    <i class="fas fa-bell-slash fa-2x mb-2"></i>
                    <p class="mb-0 small">No new notifications</p>
                </div>
            </li>
        `);
    divider.before(noNotifications);
  }
}

// Get notification icon
function getNotificationIcon(type) {
  switch (type) {
    case "appointment":
      return "calendar-check";
    case "reminder":
      return "clock";
    case "message":
      return "envelope";
    case "success":
      return "check-circle";
    case "warning":
      return "exclamation-triangle";
    case "error":
      return "exclamation-circle";
    default:
      return "bell";
  }
}

// Setup search functionality
function setupSearch() {
  var searchInput = $("#searchInput");
  var searchTimeout;

  searchInput.on("input", function () {
    clearTimeout(searchTimeout);
    var query = $(this).val().trim();

    if (query.length >= 2) {
      searchTimeout = setTimeout(function () {
        performSearch(query);
      }, 500);
    }
  });
}

// Perform search
function performSearch(query) {
  $.get("/api/search", { q: query })
    .done(function (data) {
      displaySearchResults(data.results);
    })
    .fail(function () {
      console.log("Search failed");
    });
}

// Setup date pickers
function setupDatePickers() {
  // Set minimum date to today for appointment dates
  var today = new Date().toISOString().split("T")[0];
  $('input[type="date"][name*="appointment"]').attr("min", today);

  // Set maximum date to 3 months from now
  var maxDate = new Date();
  maxDate.setMonth(maxDate.getMonth() + 3);
  $('input[type="date"][name*="appointment"]').attr(
    "max",
    maxDate.toISOString().split("T")[0]
  );
}

// Setup loading states
function setupLoadingStates() {
  // Add loading state to form submissions
  $("form").on("submit", function () {
    var submitBtn = $(this).find('button[type="submit"]');
    var originalText = submitBtn.html();

    submitBtn
      .prop("disabled", true)
      .html('<i class="fas fa-spinner fa-spin me-2"></i>Processing...');

    // Restore button after 10 seconds (safety measure)
    setTimeout(function () {
      submitBtn.prop("disabled", false).html(originalText);
    }, 10000);
  });

  // Add loading state to AJAX calls
  $(document)
    .ajaxStart(function () {
      $("body").addClass("loading-cursor");
    })
    .ajaxStop(function () {
      $("body").removeClass("loading-cursor");
    });
}

// Update appointment status
function updateAppointmentStatus(button) {
  var appointmentId = button.data("appointment-id");
  var action = button.data("action");
  var url = `/appointments/${appointmentId}/${action}`;

  if (confirm(`Are you sure you want to ${action} this appointment?`)) {
    $.post(url)
      .done(function (data) {
        if (data.success) {
          showAlert(data.message, "success");
          location.reload();
        } else {
          showAlert(data.message, "danger");
        }
      })
      .fail(function () {
        showAlert(`Failed to ${action} appointment`, "danger");
      });
  }
}

// Utility functions
function truncateText(text, length) {
  return text.length > length ? text.substring(0, length) + "..." : text;
}

function formatDate(dateString) {
  var date = new Date(dateString);
  var now = new Date();
  var diff = now - date;
  var days = Math.floor(diff / (1000 * 60 * 60 * 24));

  if (days === 0) {
    var hours = Math.floor(diff / (1000 * 60 * 60));
    if (hours === 0) {
      var minutes = Math.floor(diff / (1000 * 60));
      return minutes <= 1 ? "Just now" : `${minutes} minutes ago`;
    }
    return hours === 1 ? "1 hour ago" : `${hours} hours ago`;
  } else if (days === 1) {
    return "Yesterday";
  } else if (days < 7) {
    return `${days} days ago`;
  } else {
    return date.toLocaleDateString();
  }
}

// Mark notification as read
$(document).on("click", ".notification-item", function (e) {
  e.preventDefault();
  var notificationId = $(this).data("notification-id");

  $.post(`/notifications/${notificationId}/read`).done(function () {
    loadNotifications();
  });
});

// Add CSS for loading cursor
$("<style>")
  .text(".loading-cursor { cursor: wait !important; }")
  .appendTo("head");
