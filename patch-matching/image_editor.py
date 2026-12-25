from math import ceil, floor, pow
from typing import Dict, List, Tuple, Union

SingleChannelImage = List[List[int]]
ColoredImage = List[List[List[int]]]
Image = Union[SingleChannelImage, ColoredImage]
Kernel = List[List[float]]


BASE_ROW = 0
BASE_COL = 0
FIRST_CHANNEL = 0

SHRINK_FACTOR = 2
RIGHT_ANGLE = 90
RIGHT = 'R'
LEFT = 'L'
SHRINK_BY = 8

MAX_RGB = 255
MIN_RGB = 0

GREYSCALE_WEIGHTS = (0.299, 0.587, 0.114)

DIMENSIONS = {
    'IMMUTABLE': 0,
    'LIST': 1,
    'SINGLE_CHANNEL_IMAGE': 2,
    'MULTIPLE_CHANNEL_IMAGE': 3
}


def get_channels_dim(image: Image) -> int:
    """
    This function gets a general image and safelty inspects how much "channels" it has, while referencing to channels
    as the last dimension of the image
    :param image: An image object, of any type
    :return: the number of dimensions for image
    """
    if image is None:
        return 0

    try:
        return len(image[BASE_ROW][BASE_COL])
    except IndexError:
        try:
            return len(image[BASE_ROW])
        except IndexError:
            try:
                return len(image)
            except IndexError:
                return 1


def get_img_height(image: SingleChannelImage) -> int:
    """
    This function returns the height of a SingleChannelImage in pixels
    :param image: An image to inspect
    :return: The height of the image in pixels
    """
    return len(image)


def get_img_width(image: SingleChannelImage) -> int:
    """
    This function returns the width of a SingleChannelImage in pixels
    :param image: An image to inspect
    :return: The width of the image in pixels
    """
    return len(image[BASE_ROW])


def separate_channels(image: ColoredImage) -> List[SingleChannelImage]:
    """
    This function separates the combined color channels of an image
    :param image: A colored image, while each pixel is represented by a list of its channels values
    :return: A list of all channels, ordered by rows and columns.
    """
    channel_dimension = get_channels_dim(image)
    return [[[row[x][channel] for x, _ in enumerate(row)] for row in image] for channel in range(channel_dimension)]


def combine_channels(channels: List[SingleChannelImage]) -> ColoredImage:
    """
    This function combines a list of channels into the ColoredImage object type.
    :param channels: A list of channels to combine
    :return: An image representing the result of the combination of the channels
    """
    height, width = get_image_sizes(channels[FIRST_CHANNEL])
    return [[[channel[y][x] for channel in channels] for x in range(width)] for y in range(height)]


def rgb_to_grayscale(pixel: int) -> int:
    """
    This function returns the gray scale value of a colored pixel by the given formula
    :param pixel: A list of channel values of a specific pixel
    :return: The single grayscale value of the given pixel, rounded
    """
    assert len(pixel) == len(GREYSCALE_WEIGHTS), "pixel is not rgb"
    return round(sum([val * weight for val, weight in zip(pixel, GREYSCALE_WEIGHTS)]))


def RGB2grayscale(colored_image: ColoredImage) -> SingleChannelImage:
    """
    This function converts a ColoredImage to a SingleChannelImage
    :param colored_image: A colored image
    :return: The grayscale SingleChannelImage that matches the given colored image
    """
    return [[rgb_to_grayscale(col) for col in row] for row in colored_image]


def blur_kernel(size: int) -> Kernel:
    """
    This function creates a blur kernel of a given dimension, by the formula that was given
    :param size: The size of the blur kernel
    :return: The blur kernel of the given size
    """
    return [[(1/(pow(size, 2)))] * size] * size


def in_bounds(img: Image, y: int, x: int) -> bool:
    """
    Check whether the given pixel coordinate is inside the bounds of the given image
    :param img: Any image
    :param y: The y coordinate
    :param x: The x coordinate
    :return: True if inbound else False
    """
    height, width = get_image_sizes(img)
    if y < 0 or y > height - 1 or x < 0 or x > width - 1:
        return False

    return True


def create_surroundings_matrix(img: SingleChannelImage, y: int, x: int, kernel_size: int) -> SingleChannelImage:
    """
    Given an image, a pixel's coordinates and a kernel size, this functions slices a matching surrounding sub-matrix
    to perform the blur operation on
    :param img: The image to carve the sub-matrix from
    :param y: The starting y coordinate of the sub-matrix
    :param x: The starting x coordinate of the sub-matrix
    :param kernel_size: The kernel size which will define the size of the carved sub-matrix
    :return: The sub-matrix that matches all parameters, taken out of image
    """
    pixel = img[y][x]
    surroundings = [[pixel for _ in range(kernel_size)] for _ in range(kernel_size)]

    zero_row = y - int(kernel_size / 2)
    zero_col = x - int(kernel_size / 2)

    for row in range(kernel_size):
        for col in range(kernel_size):
            img_row, img_col = zero_row + row, zero_col + col
            if not in_bounds(img, img_row, img_col):
                continue

            surroundings[row][col] = img[img_row][img_col]

    return surroundings


def apply_kernel_to_surroundings(surrounding_matrix: SingleChannelImage, kernel: Kernel):
    """
    Given a kernel and a matching sub-matrix from an image, this functions apply the kernel to the sub-matrix
    :param surrounding_matrix:
    :param kernel:
    :return:
    """
    return [[col * kernel[row_ind][col_ind] for col_ind, col in enumerate(row)]
            for row_ind, row in enumerate(surrounding_matrix)]


def sum_matrix(matrix: List[List[Union[int, float]]]) -> Union[int, float]:
    """
    This function sums a matrix
    :param matrix: The matrix to be summed
    :return: The sum of the matrix
    """
    return sum([sum([col for col in row]) for row in matrix])


def validate_pixel(pixel: int) -> int:
    """
    This function enforces the limits of the RGB scale on a given pixel
    :param pixel: A pixel to validate
    :return: A valid pixel value that matches the given pixel
    """
    return pixel if MIN_RGB <= pixel <= MAX_RGB else MIN_RGB if pixel < MIN_RGB else MAX_RGB


def get_pixel_by_kernel(img: SingleChannelImage, kernel: Kernel, y: int, x: int) -> int:
    """
    Applies a kernel to the pixel at img at coordinates (y, x)
    :param img: The image to apply the kernel on its pixel
    :param kernel: The kernel to apply on the pixel
    :param y: The y coordinate of the pixel
    :param x: The x coordinate of the pixel
    :return: The value of the pixel after the kernel was applied on it
    """
    surrounding_matrix = create_surroundings_matrix(img, y, x, len(kernel))

    kernel_surroundings = apply_kernel_to_surroundings(surrounding_matrix, kernel)
    kernel_surroundings_sum = sum_matrix(kernel_surroundings)

    new_pixel = round(kernel_surroundings_sum)
    return validate_pixel(new_pixel)


def apply_kernel(image: SingleChannelImage, kernel: Kernel) -> SingleChannelImage:
    """
    This function applies a kernel on an entire image
    :param image: The image to apply the kernel on
    :param kernel: The kernel to apply
    :return: A new image which is the result of the application of the kernel on image
    """
    kernel_img = [[] for _ in image]

    for row_ind, row in enumerate(image):
        for col_ind, _ in enumerate(row):
            kernel_img[row_ind].append(get_pixel_by_kernel(image, kernel, row_ind, col_ind))

    return kernel_img


def get_image_sizes(img: SingleChannelImage) -> Tuple:
    """
    Returns the size of a SingleChannelImage image
    :param img: A single channel image
    :return: the height and width of the image
    """
    try:
        return get_img_height(img), get_img_width(img)
    except IndexError:
        try:
            return get_img_height(img), 0
        except IndexError:
            return 0, 0


def get_delta(cord: float) -> float:
    """
    Gets the delta between the floating point value of one of a pixel's dimensions to its corresponding pixel "cell"
    :param cord: A floating point coordinate
    :return: The difference between the coordinate
    """
    return cord - floor(cord)


def get_interpolation_neighbors(image: SingleChannelImage, y: float, x: float) -> Tuple[int, int, int, int]:
    """
    Fetches the four interpolation pixels (a, b, c, d) of a given coordinate
    :param image: The image to fetch the interpolation pixels from
    :param y: The y coordinate
    :param x: The x coordinate
    :return: The pixel values of the four interpolation pixels that match a, b, c, d in the bilinear interpolation
    formula
    """
    min_y, max_y = floor(y), ceil(y)
    min_x, max_x = floor(x), ceil(x)

    return (image[min_y][min_x],
            image[max_y][min_x],
            image[min_y][max_x],
            image[max_y][max_x])


def calculate_bilinear_interpolation(dy: float, dx: float, neighbors: Tuple[int, int, int, int]) -> int:
    """
    Given a delta of a coordinate on an image and a list of neighbors that correspond to a, b, c, d, in this order,
    from the formula, perform the bilinear interpolation calculation.
    :param dy: Delta y
    :param dx: Delta x
    :param neighbors: a, b, c, d values for the bilinear interpolation formula
    :return: The rounded result of the bilinear interpolation calculation
    """
    return round((neighbors[0] * (1 - dx) * (1 - dy)) +
                 (neighbors[1] * dy * (1 - dx)) +
                 (neighbors[2] * dx * (1 - dy)) +
                 (neighbors[3] * dx * dy))


def bilinear_interpolation(image: SingleChannelImage, y: float, x: float) -> int:
    """
    Performs a bilinear interpolation for a given 'destination' pixel
    :param image: The image to perform the bilinear integration on
    :param y: the relative y coordinate on the image
    :param x: the relative x coordinate on the image
    :return: The pixel value which is the result of the bilinear interpolation
    """
    dy, dx = get_delta(y), get_delta(x)
    neighbors = get_interpolation_neighbors(image, y, x)
    return calculate_bilinear_interpolation(dy, dx, neighbors)


def get_corners(height: int, width: int) -> List:
    """
    Calculates the y and x coordinates of the pixel in the four corners of a single channel image of size height x width
    :param height: The height of the image
    :param width: The width of the image
    :return: A list of tuples containing the coordinates of each corner, in ascending order
    """
    return [(0, 0), (0, width - 1), (height - 1, 0), (height - 1, width - 1)]


def is_corner(y: int, x: int, corners: List) -> bool:
    """
    Check whether a given coordinate exists in a list of corner points
    :param y: The y coordinate to inspect
    :param x: The x coordinate to inspect
    :param corners: A list of four corners of an image
    :return: True if it is a corner otherwise False
    """
    if (y, x) in corners:
        return True

    return False


def place_corners(resized_image: SingleChannelImage, original_image: SingleChannelImage) -> None:
    """
    This function places the exact pixel values of the four corners of 'original_image' in the corresponding corners
    of the 'resized_image'
    :param resized_image:
    :param original_image:
    """
    ((height, width), (org_height, org_width)) = (get_image_sizes(resized_image), get_image_sizes(original_image))

    resized_corners = get_corners(height, width)
    original_corners = get_corners(org_height, org_width)

    for corner_ind, corner in enumerate(resized_corners):
        original_corner = original_corners[corner_ind]
        resized_image[corner[0]][corner[1]] = original_image[original_corner[0]][original_corner[1]]


def get_projected_cords(y: int, x: int, org_height: int, org_width: int, height: int, width: int) -> Tuple[float, float]:
    """
    This function gets a coordinate of a pixel in a destination image, which is a resize of an original image, and
    calculate the projection of the coordinates on the source image. The projection is the relative y and x values
    of the destination image in relation to the original image
    :param y: The y coordinate in the destination image
    :param x: The x coordinate in the destination image
    :param org_height: The height of the source image
    :param org_width: The width of the source image
    :param height: The height of the destination image
    :param width: The width of the destination image
    :return: The relative destination coordinate projected on the original image
    """
    return (y * (org_height - 1)) / (height - 1), (x * (org_width - 1)) / (width - 1)


def project_image(resized_image: SingleChannelImage, original_image: SingleChannelImage) -> SingleChannelImage:
    """
    This function resizes a given image and puts the pixel values of the resize results in 'resized_image'
    :param resized_image: The resized image array placeholder
    :param original_image: The image to resize
    :return: The resized image
    """
    ((height, width), (org_height, org_width)) = (get_image_sizes(resized_image), get_image_sizes(original_image))
    for y in range(height):
        for x in range(width):
            y_proj, x_proj = get_projected_cords(y, x, org_height, org_width, height, width)
            resized_image[y][x] = bilinear_interpolation(original_image, y_proj, x_proj)

    return resized_image


def resize(image: SingleChannelImage, new_height: int, new_width: int) -> SingleChannelImage:
    """
    This function oversees the entire resize operation of 'image', to finally return a resized result of 'new_height' a
    nd 'new_width'
    :param image: The image to resize
    :param new_height: The requested height of the new image
    :param new_width: The requested width of the new image
    :return: A resized image in accordance to all the given parameters
    """
    org_height, org_width = get_image_sizes(image)
    if org_height == new_height and org_width == new_width:
        return copy_image(image)

    resized_image = [[0 for _ in range(new_width)] for _ in range(new_height)]
    resized_image = project_image(resized_image, image)
    place_corners(resized_image, image)
    return resized_image


def rotate_single_channel(channel: SingleChannelImage, direction: str) -> SingleChannelImage:
    """
    This function performs a rotation on a single channel of an image
    :param channel: The channel to rotate
    :param direction: a character representing the direction of the rotation (e.g. 'L' for left, 'R' for right)
    :return: The rotated channel
    """
    height, width = get_image_sizes(channel)
    rotated_channel = [[0 for _ in range(height)] for _ in range(width)]

    for row in range(width):
        for col in range(height):
            if direction == LEFT:
                rotated_channel[row][col] = channel[col][width - row - 1]
                continue

            rotated_channel[row][col] = channel[height - col - 1][row]

    return rotated_channel


def get_dimensions(image: Image) -> int:
    """
    In this targil we handle 2 types of images. In theory there can be more types. You can even treat a single pixel
    as an image. This function returns the dimensions of a given image, of any type
    :param image: an image of any type
    :return: The number of dimensions this image has
    """
    if image is None:
        return 0

    try:
        _, _, _ = len(image), len(image[BASE_ROW]), len(image[BASE_ROW][BASE_ROW])
        return 3
    except TypeError:
        try:
            _, _ = len(image), len(image[BASE_ROW])
            return 2
        except TypeError:
            try:
                return len(image)
            except TypeError:
                return 1


def rotate_colored_image(image: ColoredImage, direction: str) -> ColoredImage:
    """
    This function rotates each channel of a colored image in the same direction provided as a parameter
    :param image: A colored image to rotate
    :param direction: The direction of the rotation
    :return: A colored image which is the result of the rotation operation
    """
    channels = separate_channels(image)
    rotated_channels = []
    for channel in channels:
        rotated_channels.append(rotate_single_channel(channel, direction))

    assert len(channels) == len(rotated_channels)
    return combine_channels(rotated_channels)


def rotate_90(image: Image, direction: str) -> Image:
    """
    Oversees the entire rotation operation of an image of any type
    :param image: An image of any type to rotate
    :param direction: The direction of the required rotation
    :return: An image which is the result of the rotation operation
    """
    dimensions = get_dimensions(image)
    if dimensions == DIMENSIONS['SINGLE_CHANNEL_IMAGE']:
        return rotate_single_channel(image, direction)

    elif dimensions == DIMENSIONS['MULTIPLE_CHANNEL_IMAGE']:
        return rotate_colored_image(image, direction)

    return []


def calculate_mse(image1: SingleChannelImage, image2: SingleChannelImage) -> float:
    """
    Calculates the minimum mean squared error between two images
    :param image1: The first image
    :param image2: The second image
    :return: The minimum mse between the two images
    """
    height, width = get_image_sizes(image1)
    height2, width2 = get_image_sizes(image2)

    assert height2 == height and width2 == width

    mse_sum = 0.0
    for y in range(height):
        for x in range(width):
            mse_sum += pow(image2[y][x] - image1[y][x], 2)

    return mse_sum / (height * width)


def limit_patch(img: SingleChannelImage, y0: int, x0: int, height: int, width: int) -> Tuple:
    """
    In the calculation we can get best matches on borders. If we have a patch of a patch's vertex which oversteps any
    edge, we normalize it
    :param img: An image
    :param y0: The y of the patch vertex
    :param x0: The x of the patch vertex
    :param height: The height of the patch
    :param width: The width of the patch
    :return: All the parameters enforced to the limits of image
    """
    if x0 < 0 or y0 < 0:
        if x0 < 0:
            width += x0
            x0 = 0
        elif y0 < 0:
            height += y0
            y0 = 0

    img_height, img_width = get_image_sizes(img)
    height = height if height + y0 < img_height else abs(y0 - img_height)
    width = width if width + x0 < img_width else abs(x0 - img_width)

    return y0, x0, height, width


def patch_image(image: SingleChannelImage, y0: int, x0: int,
                height: int, width: int) -> SingleChannelImage:
    """
    Creates a patch which is a sub-matrix carved out of a given image
    :param image: An image to take the patch from
    :param y0: The y coordinate of the patch's vertex
    :param x0: The x coordinate to the patch's vertex
    :param height: The height of the patch
    :param width: The width of the patch
    :return: A new image which is a sub-matrix, carved out of image, in accordance to all parameters
    """
    patch = [[0 for _ in range(width)] for _ in range(height)]

    # y0, x0, height, width = limit_patch(image, y0, x0, height, width)

    for y in range(height):
        for x in range(width):
            patch[y][x] = image[y0 + y][x0 + x]

    return patch


def get_best_match(image: SingleChannelImage, patch: SingleChannelImage) -> Tuple:
    """
    Gets the coordinate of the vertex of the best match of patch inside image
    :param image: The image to search patch in
    :param patch: The patch to search in image
    :return: The (y, x) of the vertex of the best match to patch in image
    """
    height, width = get_image_sizes(image)
    patch_height, patch_width = get_image_sizes(patch)

    min_patch = (None, None)
    for y in range(height - patch_height + 1):
        for x in range(width - patch_width + 1):
            curr_patch = patch_image(image, y, x, patch_height, patch_width)
            curr_mse = calculate_mse(curr_patch, patch)

            if min_patch[1] is not None and curr_mse >= min_patch[1]:
                continue

            min_patch = ((y, x), curr_mse)

    return min_patch


def copy_image(image: SingleChannelImage) -> SingleChannelImage:
    """
    Performs a shallow copy of an image
    :param image: An image to copy
    :return: The copied image
    """
    return [[pixel for pixel in row] for row in image]


def shrink_image(image: SingleChannelImage, shrink_by: int) -> SingleChannelImage:
    """
    Performs a recursive shrinkage of the image by 'shrink_by'
    :param image:
    :param shrink_by:
    :return: The shrunk image
    """
    shrunk_image = copy_image(image)
    height, width = get_image_sizes(image)

    shrink_ind, factor = 1, 2
    while factor <= shrink_by:
        new_height, new_width = round(height / factor), round(width / factor)
        shrunk_image = resize(shrunk_image, new_height, new_width)

        shrink_ind += 1
        factor = pow(2, shrink_ind)

    return shrunk_image


def get_search_patch(img: SingleChannelImage, y0: int, x0: int, patch_height: int, patch_width: int) \
        -> SingleChannelImage:
    """
    We perform an octree search to find patch in image. This returns a search voxel defined by y0, x0, and the sizes
    of the voxel
    :param img: The image to get the voxel from
    :param y0: The y vertex of the voxel
    :param x0: the x vertex of the voxel
    :param patch_height: The height of the search voxel
    :param patch_width: The width of the search voxel
    :return: A voxel carved from img
    """
    # return patch_image(img, y0 - 1, x0 - 1, patch_height + 2, patch_width + 2)
    return patch_image(img, y0, x0, patch_height, patch_width)


def get_match_in_area(image: SingleChannelImage, patch: SingleChannelImage, y0: int, x0: int) -> Tuple:
    """
    Given an entire image, this finds the vertex of patch 'patch' with the minimum MSE inside a voxel of image defined
    by y0, x0.
    :param image: The image to search in
    :param patch: The patch to match
    :param y0: The y vertex of the voxel
    :param x0: The x vertex of the voxel
    :return: (y, x) vertex of the best match of patch in the voxel
    """
    patch_height, patch_width = get_image_sizes(patch)
    image_area = get_search_patch(image, y0, x0, patch_height, patch_width)
    return get_best_match(image_area, patch)


def get_search_coords(resized_img: SingleChannelImage, y0: int, x0: int, patch: SingleChannelImage):
    """
    Since we work with coordinates from a previous resize, the patch can overstep the current voxel, and the patch
    itself can overstep the new resized image. We get the voxel's and the patch's normalized values, according to the
    new resized image
    :param resized_img: The resized image to search patch in
    :param y0: The y value of the previous match projected to the resized image
    :param x0: The x value of the previous match projected to the resized image
    :param patch: The new resized patch
    :return: The vertex of the patch in the resized image and the patch's height and wisth
    """
    patch_height, patch_width = get_image_sizes(patch)
    y0, x0, patch_height, patch_width = ((2 * y0) - 1, (2 * x0) - 1, patch_height + 2, patch_width + 2)
    return limit_patch(resized_img, y0, x0, patch_height, patch_width)


def get_match(img: SingleChannelImage, patch: SingleChannelImage, prev_match: Tuple):
    """
    Gets a match to append to the list of results, according to a given image (shrunk or not), a patch, and the
    previous match from the octree search
    :param img: The image to search patch in
    :param patch: The patch to search
    :param prev_match: The match from the previous iteration of the octree search
    :return: The current octree iteration's match
    """
    prev_y, prev_x = prev_match[0][0], prev_match[0][1]
    y0, x0, patch_height, patch_width = get_search_coords(img, prev_y, prev_x, patch)
    search_area = patch_image(img, y0, x0, patch_height, patch_width)
    ((relative_y, relative_x), mse) = get_best_match(search_area, patch)

    return (relative_y + y0, relative_x + x0), mse


def find_patch(image: SingleChannelImage, patch: SingleChannelImage) -> List:
    """
    Performs the search of a patch in an image by performing the algorithm which was demanded, and then returns the
    best (y, x) match inside image according to the algorithm
    :param image: The image to search the best match of patch in
    :param patch: The patch to search in image
    :return: (y, x) of the best match
    """
    search_parameters = []

    resized_img, resized_patch = shrink_image(image, SHRINK_BY), shrink_image(patch, SHRINK_BY)
    ((match_y, match_x), mse) = get_best_match(resized_img, resized_patch)

    search_parameters.append(((match_y if match_y >= 0 else 0, match_x if match_x >= 0 else 0), mse))

    for shrink_factor in [4, 2]:
        resized_img, resized_patch = (shrink_image(image, shrink_factor),
                                      shrink_image(patch, shrink_factor))

        match = get_match(resized_img, resized_patch, search_parameters[-1])
        search_parameters.append(match)

    match = get_match(image, patch, search_parameters[-1])
    search_parameters.append(match)

    return search_parameters


def rotate_by_factor(img: SingleChannelImage, direction: str, factor: int) -> SingleChannelImage:
    """
    Rotates an image in multiplications of 90 degrees
    :param img: Image to rotate
    :param direction: The direction of the rotation
    :param factor: The factor to multiply by 90 degrees
    :return: The rotated image
    """
    for i in range(factor):
        img = rotate_90(img, direction)

    return img


def find_patch_in_img(image: SingleChannelImage, patch: SingleChannelImage) -> Dict:
    """
    Finds patch in image in four different rotations, and returns a dict of the matches in each rotation
    :param image: The image to search on
    :param patch: The patch to search
    :return: A dictionary of four rotations, each key is the rotation which is a multiplication of 90 degrees,
    containing the best matches in each rotation
    """
    matches_by_rot = {0: [], 90: [], 180: [], 270: []}

    for rotation_factor, rotation in enumerate(matches_by_rot.keys()):
        rotated_patch = rotate_by_factor(patch, LEFT, rotation_factor)
        matches_by_rot[rotation] = find_patch(image, rotated_patch)

    return matches_by_rot
