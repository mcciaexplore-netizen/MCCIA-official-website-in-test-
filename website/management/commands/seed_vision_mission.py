from django.core.management.base import BaseCommand

from website.models import VisionMission

VISION = (
    "We at MCCIA aim and strive to transform lives and establish an eco-friendly, bio-diverse environment "
    "conducive to Infrastructure development and the kindling of knowledge, standing forth as a shining "
    "nucleus of the country's technical and industrial research and an exemplar of development and growth.\n"
    "We are strong adherents of heritage preservation and actively strive to enrich lives, inspire progress, "
    "optimise resource utilisation, and advocate ethical practices toward sustainable growth, paving the "
    "way to an astounding future with opportune business possibilities."
)
MISSION = (
    "To facilitate industrial growth while balancing the socio-economic realm.\n"
    "To develop futuristic, eco-friendly and culture-centric experiences for people.\n"
    "To energise lives by optimising natural and human resourceutilisation.\n"
    "To promote research, development and production in the science and technology ecosystem.\n"
    "To ensure consistent and forethought infrastructural development and facilities.\n"
    "To endeavour towards a harmonised milieu underpinned with righteous inclusivity and social tolerance."
)


class Command(BaseCommand):
    help = 'Create the Vision and Mission text from the Figma design (only if none exists).'

    def handle(self, *args, **opts):
        if VisionMission.objects.exists():
            self.stdout.write('Already exists - nothing done.')
            return
        VisionMission.objects.create(vision=VISION, mission=MISSION)
        self.stdout.write(self.style.SUCCESS('Vision and Mission created.'))
