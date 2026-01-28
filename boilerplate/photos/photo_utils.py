from photos.models import Photo, Photographer
import photos.photographer_utils

def create_photo_with_photographer(id:int,
    width:int,
    height:int,
    url:str,
    photographer:Photographer,
    avg_color:str,
    original_url:str,
    large2x_url:str,
    large_url:str,
    medium_url:str,
    small_url:str,
    portrait_url:str,
    landscape_url:str,
    tiny_url:str,
    alt:str)->Photo:

    photo = Photo(
        id = id,
        width = width,
        height = height,
        url = url,
        photographer = photographer,
        avg_color = avg_color,
        original_url = original_url,
        large2x_url = large2x_url,
        large_url = large_url,
        medium_url = medium_url,
        small_url = small_url,
        portrait_url = portrait_url,
        landscape_url = landscape_url,
        tiny_url = tiny_url,
        alt = alt)
    photo.save()
    return photo

def create(id:int,
    width:int,
    height:int,
    url:str,
    photographer_name:str,
    photographer_url:str,
    photographer_id:int,
    avg_color:str,
    original_url:str,
    large2x_url:str,
    large_url:str,
    medium_url:str,
    small_url:str,
    portrait_url:str,
    landscape_url:str,
    tiny_url:str,
    alt:str)->Photo:

    photographer = photos.photographer_utils.get_or_create(photographer_name, photographer_url, photographer_id)
    photo = create_photo_with_photographer(
        id = id,
        width = width,
        height = height,
        url = url,
        photographer = photographer,
        avg_color = avg_color,
        original_url = original_url,
        large2x_url = large2x_url,
        large_url = large_url,
        medium_url = medium_url,
        small_url = small_url,
        portrait_url = portrait_url,
        landscape_url = landscape_url,
        tiny_url = tiny_url,
        alt = alt)

    return photo
