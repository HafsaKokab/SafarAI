from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta, date
from core.models import *
from core.services import calculate_budget

class Command(BaseCommand):
    def handle(self,*args,**options):
        demo,_=User.objects.get_or_create(username="demo",defaults={"email":"demo@smarttravel.pk","first_name":"Ayesha"})
        demo.email="demo@smarttravel.pk";demo.first_name="Ayesha";demo.set_password("demo12345");demo.save()
        Profile.objects.get_or_create(user=demo,defaults={"location":"Islamabad","bio":"Planning slow, memorable journeys."})
        Preference.objects.get_or_create(user=demo,defaults={"types":"mountains,beaches","budget_level":"medium","style":"balanced","interests":"nature,food,culture"})
        other,_=User.objects.get_or_create(username="traveller",defaults={"email":"traveller@smarttravel.pk","first_name":"Sana"})
        other.email="traveller@smarttravel.pk";other.first_name="Sana";other.set_password("demo12345");other.save()
        Profile.objects.get_or_create(user=other)
        Preference.objects.get_or_create(user=other)
        data=[
        ("Hunza","Gilgit-Baltistan","Pakistan","mountains","high","Spring to autumn","A valley of high peaks, apricot orchards and warm mountain hospitality.","Apr–Oct",18000,36.3167,74.6500,"https://images.unsplash.com/photo-1500534314209-a25ddb2bd429"),
        ("Skardu","Gilgit-Baltistan","Pakistan","mountains","high","Summer","Gateway to dramatic lakes and the great Karakoram.","May–Sep",16000,35.2978,75.6333,"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b"),
        ("Naran","Khyber Pakhtunkhwa","Pakistan","mountains","medium","Summer","A green mountain escape with alpine scenery and cool evenings.","Jun–Sep",9000,34.9072,73.6518,"https://images.unsplash.com/photo-1500530855697-b586d89ba3ee"),
        ("Murree","Punjab","Pakistan","mountains","medium","All year","Pine-covered hills and easy family getaways near Islamabad.","Mar–Nov",7000,33.9075,73.3943,"https://images.unsplash.com/photo-1441974231531-c6227db76b6e"),
        ("Lahore","Punjab","Pakistan","cities","medium","Autumn to spring","Gardens, Mughal landmarks and a celebrated food culture.","Oct–Mar",8500,31.5204,74.3587,"https://images.unsplash.com/photo-1564507592333-c60657eea523"),
        ("Islamabad","Punjab","Pakistan","cities","medium","Spring and autumn","A calm capital framed by green hills and modern avenues.","Mar–Apr, Oct–Nov",8000,33.6844,73.0479,"https://images.unsplash.com/photo-1470770841072-f978cf4d019e"),
        ("Karachi Beaches","Sindh","Pakistan","beaches","low","Winter","Coastal sunsets, beach walks and lively seaside food.","Nov–Mar",6000,24.8607,67.0011,"https://images.unsplash.com/photo-1507525428034-b723cf961d3e"),
        ("Gwadar","Balochistan","Pakistan","beaches","medium","Winter","A quiet Arabian Sea coast of dramatic cliffs and clear horizons.","Nov–Feb",9500,25.1264,62.3254,"https://images.unsplash.com/photo-1500375592092-40eb2168fd21"),
        ("Mohenjo-daro","Sindh","Pakistan","historical","low","Winter","Ancient Indus Valley remains with a powerful sense of history.","Nov–Feb",5000,27.3273,68.1356,"https://images.unsplash.com/photo-1548013146-72479768bada"),
        ("Taxila","Punjab","Pakistan","historical","low","Autumn to spring","UNESCO Buddhist sites and archaeological museums.","Oct–Mar",5500,33.7463,72.8393,"https://images.unsplash.com/photo-1599661046827-dacff0c0f10a"),
        ("Swat","Khyber Pakhtunkhwa","Pakistan","mountains","medium","Spring and summer","River valleys, forests and peaceful mountain towns.","Apr–Sep",10000,35.2227,72.4258,"https://images.unsplash.com/photo-1464278533981-50106e6176b1"),
        ("Neelum Valley","Azad Kashmir","Pakistan","mountains","medium","Summer","A long green valley of rivers, forests and remote villages.","May–Sep",11000,34.5854,73.9112,"https://images.unsplash.com/photo-1433086966358-54859d0ed716")]
        for name,region,country,typ,budget,season,desc,time,cost,lat,lon,image in data:
            dest,_=Destination.objects.update_or_create(name=name,defaults={"region":region,"country":country,"dest_type":typ,"budget_level":budget,"best_season":season,"description":desc,"best_time":time,"cost_per_day":cost,"lat":lat,"lon":lon,"cover_image":image+"?auto=format&fit=crop&w=1200&q=85"})
            for i in range(3):
                Photo.objects.update_or_create(destination=dest,url=image+f"?auto=format&fit=crop&w={900+i}",defaults={"alt":f"{name} travel view {i+1}"})
            for i in range(4):
                Attraction.objects.update_or_create(destination=dest,name=f"{name} highlight {i+1}",defaults={"description":f"A memorable stop and one of the highlights of {name}.","image":image+"?auto=format&fit=crop&w=700&q=80","lat":lat+(i*.01),"lon":lon+(i*.01)})
            for i,(activity,price) in enumerate((("Local guided walk",1500),("Food tasting",2000),("Scenic excursion",3500),("Photography tour",2500)),1):
                Activity.objects.update_or_create(destination=dest,name=f"{activity} in {name}",defaults={"cost":price})
        hunza=Destination.objects.get(name="Hunza"); lahore=Destination.objects.get(name="Lahore")
        trip,created=Trip.objects.update_or_create(user=demo,destination=hunza,title="Mediterranean Escape",defaults={"start_date":date.today()+timedelta(days=20),"days":5,"budget":90000,"interests":"nature,food","travel_type":"solo","status":"saved"})
        trip2,created2=Trip.objects.update_or_create(user=demo,destination=lahore,title="Lahore Food Weekend",defaults={"start_date":date.today()+timedelta(days=45),"days":3,"budget":30000,"interests":"food,culture","travel_type":"friends","status":"draft"})
        for t in (trip,trip2):
            t.day_rows.all().delete()
            for n in range(1,t.days+1):
                day=Day.objects.create(trip=t,number=n,title=f"Day {n} – Discover")
                if n==1: Item.objects.create(day=day,slot="morning",place="Arrival & hotel",description="Settle in and explore nearby",cost=1500,lat=t.destination.lat,lon=t.destination.lon)
                if n==2: Item.objects.create(day=day,slot="afternoon",place=t.destination.name+" viewpoint",description="Scenic stop and local lunch",cost=2500)
            estimate=calculate_budget(t.destination,t.days,t.budget,t.travel_type)
            BudgetEstimate.objects.update_or_create(trip=t,defaults=estimate)
        Favorite.objects.update_or_create(user=demo,destination=hunza); Favorite.objects.update_or_create(user=demo,destination=lahore)
        Wishlist.objects.update_or_create(user=demo,destination=Destination.objects.get(name="Skardu"),defaults={"note":"Visit in summer","target_date":date.today()+timedelta(days=180)})
        for dest,rating,comment in ((hunza,5,"A beautiful place with kind people and unforgettable views."),(lahore,4,"Excellent food and history across the old city."),(hunza,4,"Perfect for a peaceful mountain escape.")):
            Review.objects.update_or_create(user=other,destination=dest,defaults={"rating":rating,"comment":comment})
        self.stdout.write(self.style.SUCCESS("SmartTravel seed data loaded"))
