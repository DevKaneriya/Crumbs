from django.core.management.base import BaseCommand

from kb.seed_data import seed


class Command(BaseCommand):
    help = 'Load the initial policy pages, store info and FAQs into the knowledge base.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='Overwrite existing pages/store info/FAQs with the seed content.')

    def handle(self, *args, **options):
        seed(reset=options['reset'])
        self.stdout.write(self.style.SUCCESS('Knowledge base seeded.'))
