from django.contrib import admin

from .models import (Committee, Event, Milestone, VisionMission, FlagshipEvent, Initiative, Interest, NewsletterSubscriber,
                     Office, Panorama,
                     Story, StoryGroup, Testimonial, VisaContact, PastEventReport, Blog, AdvisoryContact, PastPresident, LibraryStat, LibraryCategory, CommitteeMember, Lounge, LoungeNotice, PastEventCategory, Studio)


class StoryInline(admin.TabularInline):
    model = Story
    extra = 1


@admin.register(StoryGroup)
class StoryGroupAdmin(admin.ModelAdmin):
    list_display = ('title', 'order')
    inlines = [StoryInline]


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ('group', 'caption', 'is_active', 'created_at')
    list_filter = ('group', 'is_active')


admin.site.register(NewsletterSubscriber)


class PanoramaInline(admin.StackedInline):
    model = Panorama
    extra = 1


@admin.register(Office)
class OfficeAdmin(admin.ModelAdmin):
    list_display = ('name', 'has_tour', 'order')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [PanoramaInline]


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'designation', 'is_active', 'order')
    list_editable = ('is_active', 'order')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_at', 'location', 'is_active')
    list_filter = ('location', 'is_active', 'interests')
    filter_horizontal = ('interests',)


admin.site.register(Interest)


@admin.register(FlagshipEvent)
class FlagshipEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(Initiative)
class InfoCardAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')


class CommitteeMemberInline(admin.TabularInline):
    model = CommitteeMember
    extra = 1


@admin.register(Committee)
class CommitteeAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'menu_order', 'in_cards', 'in_menu', 'is_active')
    list_editable = ('order', 'menu_order', 'in_cards', 'in_menu', 'is_active')
    inlines = [CommitteeMemberInline]


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ('year', 'title', 'order')
    list_editable = ('order',)


admin.site.register(VisionMission)


@admin.register(VisaContact, AdvisoryContact)
class VisaContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'topic', 'email', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(PastEventReport)
class PastEventReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'published_on', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(PastPresident)
class PastPresidentAdmin(admin.ModelAdmin):
    list_display = ('name', 'term', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(LibraryStat)
class LibraryStatAdmin(admin.ModelAdmin):
    list_display = ('count', 'label', 'order')
    list_editable = ('order',)


@admin.register(LibraryCategory)
class LibraryCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(Lounge)
class LoungeAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'order', 'is_active')
    list_filter = ('location',)
    list_editable = ('order', 'is_active')


@admin.register(LoungeNotice)
class LoungeNoticeAdmin(admin.ModelAdmin):
    list_display = ('text', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(PastEventCategory)
class PastEventCategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'link', 'order', 'is_active')
    list_editable = ('order', 'is_active')


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'is_active')
    list_editable = ('order', 'is_active')


from .models import ConsultationRequest


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'phone', 'domain', 'preferred_date', 'created')
    list_filter = ('domain',)
    search_fields = ('name', 'company', 'phone')


from .models import CeweVideo


@admin.register(CeweVideo)
class CeweVideoAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'youtube_id', 'order', 'is_active')
    list_editable = ('order', 'is_active')


from .models import CewePanorama


@admin.register(CewePanorama)
class CewePanoramaAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'order', 'is_active')
    list_editable = ('order', 'is_active')


from .models import AwardNomination


@admin.register(AwardNomination)
class AwardNominationAdmin(admin.ModelAdmin):
    list_display = ('award_title', 'applicant', 'email', 'phone', 'created')
    list_filter = ('award_slug',)
    search_fields = ('applicant', 'email', 'phone')
    readonly_fields = ('award_slug', 'award_title', 'applicant', 'email', 'phone', 'data', 'files', 'created')


from .models import CareerOpening, JobApplication


@admin.register(CareerOpening)
class CareerOpeningAdmin(admin.ModelAdmin):
    list_display = ('title', 'code', 'location', 'job_type', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('location', 'job_type')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'opening', 'email', 'phone', 'created')
    list_filter = ('opening',)
    search_fields = ('name', 'email', 'phone')


from .models import MembershipApplication


@admin.register(MembershipApplication)
class MembershipApplicationAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'applicant_type', 'applicant_name', 'mobile', 'email', 'gst_no', 'assigned_to', 'created')
    list_filter = ('applicant_type', 'previous_member', 'assigned_to')
    search_fields = ('organisation', 'applicant_name', 'email', 'mobile', 'gst_no')
