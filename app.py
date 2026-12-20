from flask import Flask, render_template, request
import qrcode
import io
import base64

app = Flask(__name__)


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('index.html')

    text = request.form.get('text', '').strip()
    if not text:
        return render_template('index.html', error='Please enter some text or a link')
    if len(text) > 1000:
        return render_template('index.html', error='Text is too long (max 1000 characters)', text=text)

    try:
        box_size = int(request.form.get('size', 10))
    except ValueError:
        box_size = 10
    box_size = max(5, min(box_size, 20))

    fill = request.form.get('fill', '#000000')
    back = request.form.get('back', '#ffffff')

    try:
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=box_size,
            border=4
        )
        qr.add_data(text)
        qr.make(fit=True)
        img = qr.make_image(fill_color=fill, back_color=back)
    except (ValueError, TypeError):
        return render_template('index.html', error='Could not create the QR code', text=text)

    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

    return render_template('index.html', qr_image=img_base64, text=text)


if __name__ == '__main__':
    app.run(debug=True)