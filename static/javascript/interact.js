const image = document.getElementById('my-image');
if (image) {
    const cropper = new Cropper(image, { aspectRatio: NaN, viewMode: 1 });

    function sendCropData() {
        const cropData = cropper.getData();
        fetch('/get_res', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                x: cropData.x,
                y: cropData.y,
                width: cropData.width,
                height: cropData.height
            })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Ошибка сети: ' + response.status);
            }
            return response.json();
        })
        .then(data => {
            console.log('Получено:', data);
            alert(data.message || 'Данные успешно отправлены');
        })
        .catch(error => console.error('Ошибка:', error));
    }
}