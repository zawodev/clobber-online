from django.db import migrations

# Poprawione nazwy i opisy wyzwań (badania UX: "kółko krzyżyk" sugerowało inną grę,
# a z opisów nie było wiadomo, którym kolorem się gra).
NEW_TEXTS = {
    'kółko krzyżyk': (
        'Pierwsza partia 3x3',
        'Pełna plansza 3x3, tak jak na końcu samouczka. Grasz czarnymi i zaczynasz. Dobre na początek.',
    ),
    'epic challange name here': (
        'Trzy ruchy do poduchy',
        'Krótka zagadka na prawie pustej planszy. Grasz czarnymi i zaczynasz. '
        'Wygrywa ten, kto wykona ostatnie zbicie.',
    ),
    'pole minowe': (
        'Pole minowe',
        'Duża plansza 10x10 z rozrzuconymi bierkami. Grasz czarnymi i zaczynasz. '
        'Uważaj, każdy ruch może otworzyć drogę przeciwnikowi.',
    ),
    'krąg zbożowy': (
        'Krąg zbożowy',
        'Twoja czarna bierka utknęła w środku pola białych bierek. Grasz czarnymi i zaczynasz. '
        'Pomóż jej się wydostać.',
    ),
    'romeo i julia': (
        'Romeo i Julia',
        'Dwie grupy bierek po dwóch stronach planszy. Grasz czarnymi i zaczynasz. '
        'Czy Twoje bierki zdołają się odnaleźć?',
    ),
}


def rename(apps, schema_editor):
    Challenge = apps.get_model('challenges', 'Challenge')
    for old_title, (title, description) in NEW_TEXTS.items():
        Challenge.objects.filter(title=old_title).update(title=title, description=description)


class Migration(migrations.Migration):

    dependencies = [
        ('challenges', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(rename, migrations.RunPython.noop),
    ]
