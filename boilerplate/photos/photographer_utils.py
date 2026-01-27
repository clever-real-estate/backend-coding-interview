from photos.models import Photographer

def create(name:str, url:str)->Photographer:
   person = Photographer(name=name, url=url)
   person.save()
   return (person)
