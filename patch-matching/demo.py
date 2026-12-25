"""Find a rotated crop in a synthetic grayscale image."""
from image_editor import find_patch_in_img, rotate_90


def main():
    image = [[(x*x + y*y + 3*x*y) // 90 for x in range(64)] for y in range(64)]
    patch = rotate_90([row[16:48] for row in image[16:48]], "R")
    matches = find_patch_in_img(image, patch)
    for angle, steps in matches.items():
        print(f"{angle:3} degrees: {steps[-1]}")
    assert len(matches[90]) == 4
    assert matches[90][-1] == ((16, 16), 0.0)
    assert all(steps[-1][1] > 0 for angle, steps in matches.items() if angle != 90)


if __name__ == "__main__":
    main()
