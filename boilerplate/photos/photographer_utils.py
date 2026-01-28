from photos.models import Photographer

def get_or_create(name:str, url:str, id:int)->Photographer:
   person = Photographer(name=name, url=url, id = id)
   person.save()
   return (person)
