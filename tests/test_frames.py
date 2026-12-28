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
    def _to_bytes(images, ext):
        stream = io.BytesIO()
        images[0].save(
            stream, ext, save_all=True, append_images=images[1:],
            lossless=True)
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
    def test_damaged_last_frame(self, load, images, ext):
        """The frames before a damaged one are kept."""
        data = self._to_bytes(images, ext)
        if ext == 'gif':
            data = data[:-4]
        else:
            # A webp file has to be complete, so overwrite the pixels instead.
            data = data[:-8] + b'\xff' * 8
        self._assert_frames(load(data, ext), images[:2])

    @pytest.mark.parametrize('ext', ['gif', 'webp'])
    def test_no_frame_left(self, load, images, ext):
        with pytest.raises(ValueError):
            load(self._to_bytes(images, ext)[:30], ext)

    @pytest.mark.parametrize('ext', ['gif', 'webp', 'png'])
    def test_empty_file(self, load, ext):
        with pytest.raises(ValueError):
            load(b'', ext)
