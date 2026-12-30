"""The photo buttons, and opening and saving photos. The main page and the demo page both use this file.

Streamlit's own upload box loses a photo when the phone drops the connection, which happens while the camera or
gallery is open. Our buttons keep the photo on the phone and send it once the connection is back.
"""
import base64
import io

import streamlit as st
from PIL import Image, ImageOps

import words as w

try:  # lets iPhone HEIC photos open
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

HTML = """
<div class="box">
  <p class="label"></p>
  <div class="row"><button class="camera"></button><button class="gallery"></button></div>
  <p class="status" role="status"></p>
  <input class="cameraFile" type="file" accept="image/*" capture="environment" hidden>
  <input class="galleryFile" type="file" accept="image/*" hidden>
</div>"""

CSS = """
.box {border: 1px dashed var(--st-border-color, #ccc); border-radius: 12px; padding: 16px; font-family: var(--st-font)}
.box.over {border-color: #C2410C}
p {margin: 0; color: var(--st-text-color)}
.row {display: flex; flex-wrap: wrap; gap: 12px; margin-top: 12px}
button {flex: 1 1 200px; max-width: 420px; padding: 16px; border-radius: 10px; border: 2px solid #C2410C; font: inherit;
        font-size: 18px; font-weight: 600; cursor: pointer; background: #C2410C; color: white}
.camera + .gallery {background: transparent; color: #C2410C}
button:disabled {opacity: .5}
.status:not(:empty) {margin-top: 12px}
@media (pointer: fine) {  /* a computer: no phone camera, so one button is enough */
  .camera {display: none}
  .camera + .gallery {background: #C2410C; color: white}
}"""

JS = """
const LONGEST = 2048;                       // the app never uses more pixels than this
const waiting = (window.solarsnapPhotos ??= {});  // photos that have not reached the app yet, one per page

const connected = () => document.querySelector('[data-test-connection-state]')
                          ?.getAttribute('data-test-connection-state') === 'CONNECTED';

const read = (blob) => new Promise((done, fail) => {
  const reader = new FileReader();
  reader.onload = () => done(reader.result);
  reader.onerror = () => fail(reader.error);
  reader.readAsDataURL(blob);
});

async function shrink(file) {               // a smaller photo is sent much faster on mobile data
  try {
    const picture = await createImageBitmap(file);
    const scale = LONGEST / Math.max(picture.width, picture.height);
    if (scale >= 1) return file;
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(picture.width * scale);
    canvas.height = Math.round(picture.height * scale);
    const pen = canvas.getContext('2d');
    pen.imageSmoothingQuality = 'high';
    pen.drawImage(picture, 0, 0, canvas.width, canvas.height);
    return await new Promise((done) => canvas.toBlob((small) => done(small || file), 'image/jpeg', 0.95));
  } catch { return file; }                  // the browser can't open this type (such as HEIC): send it as it is
}

export default function ({ parentElement, data, setTriggerValue }) {
  const find = (name) => parentElement.querySelector('.' + name);
  const box = find('box'), status = find('status'), buttons = [find('camera'), find('gallery')];
  find('label').textContent = data.label;
  buttons[0].textContent = data.camera;
  buttons[1].textContent = matchMedia('(pointer: fine)').matches ? data.choose : data.gallery;

  let problem = '';
  const show = () => {
    const photo = waiting[data.page];
    if (photo) problem = '';
    status.textContent = photo ? data.sending : problem;
    buttons.forEach((b) => (b.disabled = Boolean(photo)));
  };

  const pick = async (file) => {
    if (!file) return;
    waiting[data.page] = { text: null, sent: 0 };
    show();
    try {
      // the number in front tells the app's answers to different photos apart
      waiting[data.page] = { text: Date.now() + '|' + await read(await shrink(file)), sent: 0 };
      send();
    } catch {
      delete waiting[data.page];
      problem = data.failed;
      show();
    }
  };

  // Send when connected. If the connection drops, or nothing happens for 30 seconds, send again.
  const send = () => {
    const photo = waiting[data.page];
    if (!photo?.text) return;
    if (!connected()) photo.sent = 0;
    else if (Date.now() - photo.sent > 30000) {
      photo.sent = Date.now();
      setTriggerValue('photo', photo.text);
    }
  };

  buttons.forEach((button, i) => {
    const input = find(i ? 'galleryFile' : 'cameraFile');
    button.onclick = () => input.click();
    input.onchange = () => { pick(input.files[0]); input.value = ''; };
  });
  box.ondragover = (e) => { e.preventDefault(); box.classList.add('over'); };
  box.ondragleave = () => box.classList.remove('over');
  box.ondrop = (e) => { e.preventDefault(); box.classList.remove('over'); pick(e.dataTransfer.files[0]); };

  show();
  const timer = setInterval(() => { show(); send(); }, 100);
  return () => clearInterval(timer);
}

"""

DONE_JS = """
export default function ({ data }) {        // the app has the photo now, so stop sending it
  const waiting = window.solarsnapPhotos ?? {};
  if (waiting[data.page]?.text?.startsWith(data.number + '|')) delete waiting[data.page];
}
"""

photo_buttons = st.components.v2.component("photo_buttons", html=HTML, css=CSS, js=JS)
photo_arrived = st.components.v2.component("photo_arrived", js=DONE_JS)


def to_jpeg(img):
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", quality=95)
    return buffer.getvalue()


def open_photo(file):
    """Turn the photo the right way up, shrink very large ones and give it back as a JPEG."""
    img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    img.thumbnail((2048, 2048))
    return to_jpeg(img)


def keep_photo(page, file):
    """Remember the photo, then run the page again: from then on the page checks it instead of asking for one."""
    try:
        st.session_state[f"{page}_photo"] = open_photo(file)
        st.session_state.pop(f"{page}_error", None)
    except Exception:
        st.session_state[f"{page}_error"] = (w.BAD_PHOTO, "")
    st.rerun()


def ask_for_photo(page, label):
    """Show the photo buttons."""
    if f"{page}_error" in st.session_state:  # the last photo did not work: say so, and forget it on the phone too
        photo_arrived(key=f"{page}_arrived", data={"page": page, "number": st.session_state.get(f"{page}_number")})
        message, detail = st.session_state[f"{page}_error"]
        st.error(message)
        if detail:
            st.caption(detail)
    answer = photo_buttons(key=f"{page}_buttons", on_photo_change=lambda: None, data={
        "page": page, "label": label, "camera": w.BUTTON_CAMERA, "gallery": w.BUTTON_GALLERY,
        "choose": w.BUTTON_CHOOSE, "sending": w.SENDING, "failed": w.BAD_PHOTO})
    if answer.photo:
        number, photo = answer.photo.split("|", 1)
        st.session_state[f"{page}_number"] = number
        keep_photo(page, io.BytesIO(base64.b64decode(photo.partition(",")[2])))


def check_kept_photo(page, busy, check):
    """Run check(photo) once. The result is kept in session_state, so it is still here after a visit to another page."""
    photo_arrived(key=f"{page}_arrived", data={"page": page, "number": st.session_state.get(f"{page}_number")})
    try:
        with st.spinner(busy):
            st.session_state[f"{page}_result"] = check(st.session_state[f"{page}_photo"])
    except Exception as error:
        detail = str(error)[:300] if isinstance(error, RuntimeError) else type(error).__name__
        st.session_state[f"{page}_error"] = (w.CHECK_FAILED, detail)
    del st.session_state[f"{page}_photo"]
    st.rerun()


def forget(page):
    st.session_state.pop(f"{page}_result", None)
    st.session_state.pop(f"{page}_error", None)
