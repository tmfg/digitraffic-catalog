"""The front page's newsletter subscription section."""

import pytest
from ckan.tests import factories

NEWSLETTER_LINK = (
    '<a class="newsletter-cta" href="https://sidosryhmayhteistyo.fintraffic.fi/" '
    'target="_blank" rel="noopener noreferrer">'
)


@pytest.mark.usefixtures("with_plugins")
class TestHomePageNewsletter:
    def test_anonymous_visitor_sees_the_newsletter_section(self, app):
        # when
        body = app.get("/fi/").body

        # then
        assert "Uutiskirje" in body
        assert "Tilaa liikenteen tietopalveluiden uutiskirje" in body
        assert "Tilaa sidosryhmäuutiskirje" in body
        assert NEWSLETTER_LINK in body

    def test_logged_in_user_sees_the_newsletter_section(self, app):
        # given
        user = factories.UserWithToken()

        # when
        body = app.get("/fi/", headers={"Authorization": user["token"]}).body

        # then
        assert "Tilaa sidosryhmäuutiskirje" in body
        assert NEWSLETTER_LINK in body

    def test_section_is_translated_to_swedish(self, app):
        # when
        body = app.get("/sv/").body

        # then
        assert "Nyhetsbrev" in body
        assert "Prenumerera på nyhetsbrevet för trafikdatatjänster" in body
        assert "Prenumerera på nyhetsbrevet</span>" in body


@pytest.mark.usefixtures("with_plugins")
class TestGuidesPage:
    def test_guides_page_is_available_and_linked_from_the_navigation(self, app):
        # when
        page = app.get("/fi/instructions")
        home = app.get("/fi/").body

        # then
        assert "<h1 class=\"page-heading\">Ohjeet</h1>" in page.body
        assert 'href="/fi/instructions"' in home
