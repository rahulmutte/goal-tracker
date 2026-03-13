$(document).ready(function() {
    // Form validation via jQuery
    $('#goalForm').on('submit', function(event) {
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
    $('.delete-btn').on('click', function(e) {
        e.preventDefault();
        let confirmed = confirm("Are you sure you want to permanently delete this goal? This cannot be undone.");
        if (confirmed) {
            const form = $(this).closest('form');
            $(this).closest('.col-lg-4').fadeOut(400, function() {
                form.submit();
            });
        }
    });

    // Auto dismiss Flash alerts
    window.setTimeout(function() {
        $(".alert-success, .alert-primary").fadeTo(500, 0).slideUp(500, function(){
            $(this).remove(); 
        });
    }, 4000);
});
