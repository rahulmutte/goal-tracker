$(document).ready(function () {
    // Form validation via jQuery
    $('#goalForm').on('submit', function (event) {
        let isValid = true;
        let startDate = $('#start_date').val();
        let deadline = $('#deadline').val();

        if (startDate && deadline && startDate > deadline) {
            $('#deadline').addClass('is-invalid');
            $('#deadlineError').show();
            isValid = false;
        } else {
            $('#deadline').removeClass('is-invalid');
            $('#deadlineError').hide();
        }

        if (!this.checkValidity()) {
            isValid = false;
        }

        $(this).addClass('was-validated');
        if (!isValid) {
            event.preventDefault();
            event.stopPropagation();
        }
    });

    // Confirmation on deletion logic
    $('.delete-btn').on('click', function (e) {
        e.preventDefault();
        let confirmed = confirm("Are you sure you want to permanently delete this goal? This cannot be undone.");
        if (confirmed) {
            const form = $(this).closest('form');
            $(this).closest('.col-lg-4').fadeOut(400, function () {
                form.submit();
            });
        }
    });

    // Auto dismiss Flash alerts & trigger confetti
    const successAlerts = $('.alert-success');
    if (successAlerts.length > 0) {
        successAlerts.each(function () {
            const msgText = $(this).text().toLowerCase();
            // Trigger beautiful multi-burst confetti if it's a celebratory action
            if (msgText.includes("added") || msgText.includes("launched") || msgText.includes("100%")) {
                var duration = 3 * 1000;
                var animationEnd = Date.now() + duration;
                var defaults = { startVelocity: 30, spread: 360, ticks: 60, zIndex: 9999 };

                function randomInRange(min, max) {
                    return Math.random() * (max - min) + min;
                }

                var interval = setInterval(function () {
                    var timeLeft = animationEnd - Date.now();

                    if (timeLeft <= 0) {
                        return clearInterval(interval);
                    }

                    var particleCount = 50 * (timeLeft / duration);
                    confetti(Object.assign({}, defaults, { particleCount, origin: { x: randomInRange(0.1, 0.3), y: Math.random() - 0.2 } }));
                    confetti(Object.assign({}, defaults, { particleCount, origin: { x: randomInRange(0.7, 0.9), y: Math.random() - 0.2 } }));
                }, 250);
            }
        });
    }

    window.setTimeout(function () {
        $(".alert-success, .alert-primary").fadeTo(500, 0).slideUp(500, function () {
            $(this).remove();
        });
    }, 4500);

    // Initialize Animate On Scroll (Dynamic Page Tracking)
    if (typeof AOS !== 'undefined') {
        AOS.init({
            duration: 800,
            easing: 'ease-out-cubic',
            once: true,
            offset: 50
        });
    }

    // Quote of the Day Logic
    const quotes = [
        { text: "You have power over your mind - not outside events. Realize this, and you will find strength.", author: "Marcus Aurelius" },
        { text: "It always seems impossible until it's done.", author: "Nelson Mandela" },
        { text: "Success is not final, failure is not fatal: it is the courage to continue that counts.", author: "Winston Churchill" },
        { text: "What you get by achieving your goals is not as important as what you become by achieving your goals.", author: "Zig Ziglar" },
        { text: "Believe you can and you're halfway there.", author: "Theodore Roosevelt" },
        { text: "Act as if what you do makes a difference. It does.", author: "William James" },
        { text: "Do not wait to strike till the iron is hot, but make it hot by striking.", author: "William Butler Yeats" }
    ];

    // Pick daily quote based on date to keep it consistent for the day
    const d = new Date();
    const quoteIndex = (d.getFullYear() + d.getMonth() + d.getDate()) % quotes.length;
    const dailyQuote = quotes[quoteIndex];

    $('#daily-quote').text('"' + dailyQuote.text + '"');
    $('#quote-author').text("- " + dailyQuote.author);

    // Gratitude Journal Logic
    const savedGratitude = localStorage.getItem('dailyGratitude');
    const gratitudeDate = localStorage.getItem('gratitudeDate');
    const currentDateString = d.toDateString();

    if (savedGratitude && gratitudeDate === currentDateString) {
        // Already logged gratitude today
        $('#gratitude-input').closest('.form-floating').addClass('d-none');
        $('#gratitude-text').text(savedGratitude);
        $('#gratitude-display').removeClass('d-none');
    }

    $('#save-gratitude').on('click', function () {
        const text = $('#gratitude-input').val().trim();
        if (text) {
            localStorage.setItem('dailyGratitude', text);
            localStorage.setItem('gratitudeDate', currentDateString);

            $('#gratitude-input').closest('.form-floating').slideUp();
            $('#gratitude-text').text(text);
            $('#gratitude-display').hide().removeClass('d-none').slideDown();

            // Celebration confetti for showing gratitude
            if (typeof confetti === 'function') {
                confetti({
                    particleCount: 80,
                    spread: 80,
                    origin: { y: 0.6 },
                    colors: ['#10b981', '#f472b6', '#38bdf8']
                });
            }
        }
    });

    $('#gratitude-input').on('keypress', function (e) {
        if (e.which == 13) {
            $('#save-gratitude').click();
        }
    });

    // Dark Mode Toggle Logic
    const toggleBtn = $('#theme-toggle');
    const themeIcon = $('#theme-icon');

    // Check saved theme from localStorage
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        $('html').attr('data-theme', 'dark');
        themeIcon.removeClass('bi-moon-stars-fill text-warning').addClass('bi-sun-fill text-warning');
    }

    toggleBtn.on('click', function () {
        if ($('html').attr('data-theme') === 'dark') {
            $('html').removeAttr('data-theme');
            localStorage.setItem('theme', 'light');
            themeIcon.removeClass('bi-sun-fill text-warning').addClass('bi-moon-stars-fill text-warning');
        } else {
            $('html').attr('data-theme', 'dark');
            localStorage.setItem('theme', 'dark');
            themeIcon.removeClass('bi-moon-stars-fill text-warning').addClass('bi-sun-fill text-warning');
        }
    });
});
