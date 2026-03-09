document.addEventListener('DOMContentLoaded', function() {
    // BMI Form
    document.getElementById('bmiForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        fetch('/calculate_bmi', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            document.getElementById('bmiResult').innerHTML = data.result;
            document.getElementById('bmiResult').style.display = 'block';
        });
    });

    // Age Form
    document.getElementById('ageForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        fetch('/calculate_age', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            document.getElementById('ageResult').innerHTML = data.result;
            document.getElementById('ageResult').style.display = 'block';
        });
    });

    // Calories Form
    document.getElementById('caloriesForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        fetch('/calculate_calories', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            document.getElementById('caloriesResult').innerHTML = data.result;
            document.getElementById('caloriesResult').style.display = 'block';
        });
    });

    // Detect Blood Pressure Form
    document.getElementById('detectBloodPressureForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        fetch('/detect_blood_pressure', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            document.getElementById('detectBloodPressureResult').innerHTML = data.result;
            document.getElementById('detectBloodPressureResult').style.display = 'block';
        });
    });

    // Detect Food Form
    document.getElementById('detectFoodForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        fetch('/detect_food', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            document.getElementById('detectFoodResult').innerHTML = data.result;
            document.getElementById('detectFoodResult').style.display = 'block';
        });
    });

    // Image preview functionality with validation
    document.getElementById('gambar').addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            // Validate file type
            const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
            if (!validTypes.includes(file.type)) {
                alert('Harap upload file gambar yang valid (JPEG, PNG, GIF, WebP)');
                this.value = '';
                document.getElementById('imagePreview').style.display = 'none';
                return;
            }

            // Validate file size (max 5MB)
            if (file.size > 5 * 1024 * 1024) {
                alert('Ukuran file terlalu besar. Maksimal 5MB.');
                this.value = '';
                document.getElementById('imagePreview').style.display = 'none';
                return;
            }

            const reader = new FileReader();
            reader.onload = function(e) {
                document.getElementById('previewImg').src = e.target.result;
                document.getElementById('imagePreview').style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else {
            document.getElementById('imagePreview').style.display = 'none';
        }
    });
});