from photos.models import Photo, Photographer
import photos.photographer_utils

def create(origional_id:int,
    height:int,
    width:int,
    url:str,
    photographer_name:str,
    photographer_url:str,
    origional_photographer_id:int,
    avg_color:int,
    large2x_url:str,
    large_url:str,
    medium_url:str,
    small_url:str,
    portrait_url:str,
    landscape_url:str,
    tiny_url:str,
    alt:str)->Photo:

    photographer = photos.photographer_utils.create(photographer_name, photographer_url, origional_photographer_id)

    photo = Photo(
        origional_id = origional_id,
        height = height,
        width = width,
        url = url,
        photographer = photographer,
        avg_color = avg_color,
        original_url = url,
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
