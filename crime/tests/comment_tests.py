from django.test import Client, TestCase
from django.urls import reverse
from django_comments import get_form, get_model

from crime.models import Crime


class CommentTestCase(TestCase):
    """
    Test posting comments on a crime report through the real site URLs and templates.
    """
    fixtures = ['crime/fixtures/crimes']

    def setUp(self):
        self.crime = Crime.objects.get(pk=1)
        self.show_url = self.crime.get_absolute_url()

    def comment_data(self, **fields):
        data = get_form()(self.crime).generate_security_data()
        data.update({
            'name': 'Ali',
            'email': 'ali@example.test',
            'url': '',
            'comment': 'I saw this happen.',
            'honeypot': '',
            'post': 'Post',
        })
        data.update(fields)
        return data

    def post_comment(self, client=None, **fields):
        return (client or self.client).post(reverse('comments-post-comment'), self.comment_data(**fields))

    def test_show_page_has_comment_form(self):
        response = self.client.get(self.show_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'action="%s"' % reverse('comments-post-comment'))
        self.assertContains(response, 'name="security_hash"')
        self.assertContains(response, 'name="honeypot"')
        self.assertContains(response, 'name="post"')
        self.assertContains(response, 'name="preview"')

    def test_comment_form_uses_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)
        self.assertContains(client.get(self.show_url), 'name="csrfmiddlewaretoken"')
        self.assertEqual(self.post_comment(client).status_code, 403)
        self.assertFalse(get_model().objects.exists())

    def test_post_comment(self):
        response = self.post_comment()
        comment = get_model().objects.get()
        self.assertRedirects(response, reverse('comments-comment-done') + '?c=%d' % comment.pk)
        self.assertEqual(comment.content_object, self.crime)
        self.assertEqual(comment.name, 'Ali')
        self.assertTrue(comment.is_public)

        posted = self.client.get(response['Location'])
        self.assertTemplateUsed(posted, 'comments/posted.html')
        self.assertContains(posted, 'I saw this happen.')
        self.assertContains(posted, 'Back to <a href="%s">Terrible Crime</a>' % self.show_url)
        self.assertContains(posted, 'href="%s"' % reverse('main-recent-commented'))

        show = self.client.get(self.show_url)
        self.assertContains(show, 'I saw this happen.')
        self.assertContains(show, '1 comment')

    def test_commented_crime_is_listed_as_recently_commented(self):
        self.assertEqual(list(self.client.get(reverse('main-recent-commented')).context['crimes']), [])
        self.post_comment()
        response = self.client.get(reverse('main-recent-commented'))
        self.assertEqual(list(response.context['crimes']), [self.crime])
        self.assertContains(response, 'href="%s"' % self.show_url)

    def test_preview_does_not_save(self):
        data = self.comment_data(comment='**Bold** text')
        del data['post']
        data['preview'] = 'Preview'
        response = self.client.post(reverse('comments-post-comment'), data)
        self.assertTemplateUsed(response, 'comments/preview.html')
        self.assertContains(response, '<strong>Bold</strong>')
        self.assertFalse(get_model().objects.exists())

    def test_missing_fields_show_errors(self):
        response = self.post_comment(name='', email='', comment='')
        self.assertTemplateUsed(response, 'comments/preview.html')
        self.assertContains(response, 'class="errors"', count=3)
        self.assertFalse(get_model().objects.exists())

    def test_filled_honeypot_is_rejected(self):
        response = self.post_comment(honeypot='spam')
        self.assertEqual(response.status_code, 400)
        self.assertFalse(get_model().objects.exists())

    def test_tampered_security_hash_is_rejected(self):
        response = self.post_comment(security_hash='0' * 40)
        self.assertEqual(response.status_code, 400)
        self.assertFalse(get_model().objects.exists())

    def test_comment_markdown_is_made_safe(self):
        self.post_comment(comment='<script>alert(1)</script> [click](javascript:alert(2)) _ok_')
        response = self.client.get(self.show_url)
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertNotContains(response, 'javascript:alert(2)')
        self.assertContains(response, '<em>ok</em>')

