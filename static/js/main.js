function togglePassword(inputId, button) {
    var input = document.getElementById(inputId);
    if (input.type === 'password') {
        input.type = 'text';
        button.textContent = 'Hide';
    } else {
        input.type = 'password';
        button.textContent = 'Show';
    }
}

function previewImage(input, imageId) {
    var image = document.getElementById(imageId);
    if (input.files && input.files[0]) {
        image.src = URL.createObjectURL(input.files[0]);
        image.classList.remove('d-none');
    }
}


function setupDates(fromId, toId) {
    var fromBox = document.getElementById(fromId);
    var toBox = document.getElementById(toId);
    if (!fromBox || !toBox) {
        return;
    }
    var now = new Date();
    var today = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().split('T')[0];
    fromBox.min = today;
    toBox.min = today;
    fromBox.addEventListener('change', function () {
        toBox.min = fromBox.value;
        if (toBox.value && toBox.value < fromBox.value) {
            toBox.value = fromBox.value;
        }
    });
}

function showPhoto(source, thumb) {
    document.getElementById('mainPhoto').src = source;
    var thumbs = document.querySelectorAll('.thumb');
    for (var i = 0; i < thumbs.length; i++) {
        thumbs[i].classList.remove('active');
    }
    thumb.classList.add('active');
}
