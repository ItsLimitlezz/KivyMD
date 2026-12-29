# the new tests, copied from kivy/tests/test_image.py
import io

import pytest


class TestImageIOFrames:
    """ImageIO must load every frame of an animated image, but only the first
    image of a file with several pages or sizes."""

    @pytest.fixture(params=['file', 'memory'])
    def load(self, request, tmp_path):
        """Load an image with ImageIO, from a file or from memory."""
        from kivy.core.image import ImageLoader

        loader = ImageLoader.loaders_by_name.get('imageio')
        if loader is None:
            pytest.skip('The imageio image provider is not available')

        def load(data, ext):
            assert ext in loader.extensions()
            if request.param == 'memory':
                stream = io.BytesIO(data)
                return loader('image', ext=ext, rawdata=stream, inline=True)
            filename = tmp_path / f'image.{ext}'
            filename.write_bytes(data)
            return loader(str(filename))

        return load

    @pytest.fixture
    def images(self):
        """The last image differs in one pixel only, and an animated file only
        has to store this pixel."""
        PILImage = pytest.importorskip('PIL.Image')
        images = [
            PILImage.new('RGB', (4, 4), color)
            for color in ((255, 0, 0), (0, 255, 0))]
        images.append(images[-1].copy())
        images[-1].putpixel((1, 2), (0, 0, 255))
        return images

    @staticmethod
    def _to_bytes(images, ext, **options):
        stream = io.BytesIO()
        images[0].save(
            stream, ext, save_all=True, append_images=images[1:],
            lossless=True, **options)
        return stream.getvalue()

    @staticmethod
    def _assert_frames(image, expected):
        assert len(image._data) == len(expected)
        for frame, expected_frame in zip(image._data, expected):
            assert frame.fmt == 'rgba'
            assert frame.size == expected_frame.size
            assert frame.data == expected_frame.convert('RGBA').tobytes()

    @pytest.mark.parametrize('ext', ['gif', 'webp'])
    def test_animated_image(self, load, images, ext):
        data = self._to_bytes(images, ext)
        self._assert_frames(load(data, ext), images)

    @pytest.mark.parametrize('ext', ['gif', 'webp'])
    def test_transparent_frame(self, load, images, ext):
        """A frame without a visible pixel isn't a damaged one."""
        images = [image.convert('RGBA') for image in images]
        images[0].paste((0, 0, 0, 0), (0, 0, 4, 4))
        data = self._to_bytes(images, ext)
        self._assert_frames(load(data, ext), images)

    def test_webp_drawing_modes(self, load):
        """A square moves over a transparent image and over a green one, then
        it gets a hole. Pillow stores this with frames that clear their area
        afterwards, that are drawn over the previous image, and that replace
        its pixels."""
        PILImage = pytest.importorskip('PIL.Image')
        images = []
        for color in ((0, 0, 0, 0), (0, 255, 0, 255)):
            for x in (0, 6, 12):
                images.append(PILImage.new('RGBA', (16, 16), color))
                images[-1].paste((255, 0, 0, 255), (x, x, x + 4, x + 4))
        images.append(images[-1].copy())
        images[-1].paste((0, 0, 0, 0), (12, 12, 14, 14))
        data = self._to_bytes(images, 'webp')
        self._assert_frames(load(data, 'webp'), images)

    def test_webp_color_profile(self, load, images):
        ImageCms = pytest.importorskip('PIL.ImageCms')
        profile = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'))
        # Swap red and green, so that it makes a difference.
        first, last = b'rXYZ', b'gXYZ'
        profile = last.join(
            part.replace(last, first)
            for part in profile.tobytes().split(first))
        still, = load(
            self._to_bytes(images[:1], 'webp', icc_profile=profile),
            'webp')._data
        assert still.data != images[0].convert('RGBA').tobytes()
        frames = load(
            self._to_bytes(images, 'webp', icc_profile=profile), 'webp')._data
        assert len(frames) == 3
        assert frames[0].data == still.data

    def test_webp_unknown_chunk(self, load, images):
        data = self._to_bytes(images, 'webp')
        position = data.rindex(b'ANMF')
        # There is one more byte after a chunk with an odd size.
        chunk = b'TEST\x01\0\0\0a\0'
        size = (len(data) + len(chunk) - 8).to_bytes(4, 'little')
        data = data[:4] + size + data[8:position] + chunk + data[position:]
        self._assert_frames(load(data, 'webp'), images)

    def test_webp_frame_outside_of_the_image(self, load, images):
        data = bytearray(self._to_bytes(images, 'webp'))
        position = data.rindex(b'ANMF') + 8
        data[position:position + 3] = b'\xff' * 3
        self._assert_frames(load(bytes(data), 'webp'), images[:2])

    @pytest.mark.parametrize('ext', ['gif', 'webp'])
    def test_memory_limit(self, load, images, ext, monkeypatch):
        """If the frames need too much memory, only the first one is loaded."""
        from kivy.config import Config
        from kivy.core.image import img_imageio

        warnings = []
        monkeypatch.setattr(img_imageio.Logger, 'warning', warnings.append)

        def set_limit(value):
            monkeypatch.setitem(Config['image'], 'max_animation_size', value)

        # Four of these frames need exactly 1 MB.
        images = [image.resize((256, 256), 0) for image in images * 2][:5]
        four_frames = self._to_bytes(images[:4], ext)
        five_frames = self._to_bytes(images, ext)

        set_limit('1')
        self._assert_frames(load(four_frames, ext), images[:4])
        assert not warnings

        image = load(five_frames, ext)
        self._assert_frames(image, images[:1])
        warning, = warnings
        assert f'<{image.filename}>' in warning
        assert '5 frames need 2 MB' in warning
        assert 'limit is 1 MB' in warning
        assert '[image] max_animation_size' in warning

        for value in ('2', '0'):  # 0 is no limit
            set_limit(value)
            self._assert_frames(load(five_frames, ext), images)

        # The limit isn't for an image with one frame.
        set_limit('1')
        images = [images[0].resize((520, 520))]
        data = self._to_bytes(images, ext)
        self._assert_frames(load(data, ext), images)
        assert len(warnings) == 1

    def test_pages_are_not_frames(self, load, images):
        data = self._to_bytes(images, 'tiff')
        self._assert_frames(load(data, 'tiff'), images[:1])

    def test_sizes_are_not_frames(self, load, images):
        image = images[0].resize((32, 32))
        stream = io.BytesIO()
        image.save(stream, 'ico', sizes=[(16, 16), (32, 32)])
        frame, = load(stream.getvalue(), 'ico')._data
        assert frame.size in ((16, 16), (32, 32))
        assert frame.data == image.resize(frame.size).convert('RGBA').tobytes()

    @pytest.mark.parametrize('ext', ['gif', 'webp'])
    def test_incomplete_last_frame(self, load, images, ext):
        """The frames before an incomplete one are kept."""
        data = self._to_bytes(images, ext)[:-4]
        self._assert_frames(load(data, ext), images[:2])

    def test_damaged_last_frame(self, load, images):
        data = self._to_bytes(images, 'webp')[:-8] + b'\xff' * 8
        self._assert_frames(load(data, 'webp'), images[:2])

    @pytest.mark.parametrize('ext', ['gif', 'webp'])
    def test_no_frame_left(self, load, images, ext):
        with pytest.raises(ValueError):
            load(self._to_bytes(images, ext)[:30], ext)

    @pytest.mark.parametrize('ext', ['gif', 'webp', 'png'])
    def test_empty_file(self, load, ext):
        with pytest.raises(ValueError):
            load(b'', ext)
