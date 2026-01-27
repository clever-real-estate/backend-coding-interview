from photos.models import Photographer

def create(name:str, url:str, origional_id:int)->Photographer:
   person = Photographer(name=name, url=url, origional_id = origional_id)
   person.save()
   return (person)
