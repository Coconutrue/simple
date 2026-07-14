import cv2
import numpy as np

def clear_fon_black(path, save):
    image = cv2.imread(path)
    mask = np.zeros(image.shape[:2], np.uint8)
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)


    rect = (100, 100, image.shape[1]-100, image.shape[0]-100) #тут должно быть уэе новое изображение которое пользователь выделил =>  

    image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    image = cv2.GaussianBlur(image, (9, 9), 0)

    cv2.grabCut(image, mask, rect, bgdModel, fgdModel, 5, cv2.GC_INIT_WITH_RECT)

    kernel = np.ones((5, 5), np.uint8)
    # image = cv2.filter2D(image, -1, kernel)
    mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
    image = image * mask2[:, :, np.newaxis]
    alpha_channel = mask2 * 25
    rgba = cv2.merge((*cv2.split(image), alpha_channel))
    # cv2.imshow('Non', rgba)
    # cv2.waitKey(0)
    cv2.imwrite(save, rgba)


clear_fon_black('images/1de35348990b67b7491660af0a3851f9.jpg', 'images/res/grabcut_transparency.png')