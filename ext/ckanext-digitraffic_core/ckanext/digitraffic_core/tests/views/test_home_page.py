"""The front page's newsletter subscription section."""

import pytest
from ckan.plugins import toolkit
from ckan.tests import factories
from ckanext.digitraffic_core.helpers.helpers import PRIVACY_POLICY_URLS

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


@pytest.mark.usefixtures("with_plugins")
class TestFooterLocalization:
    @pytest.mark.parametrize(
        "lang, present, absent",
        [
            ("fi", ["Liikennetilanne", "Saavutettavuus", "Palaute"], ["Accessibility"]),
            ("en", ["Traffic Situation", "Accessibility", "Contact information"], ["Palaute", "Feedback<"]),
            ("sv", ["Trafikläget", "Tillgänglighetsutlåtande", "Kontaktinformation"], ["Palaute", "Feedback<"]),
        ],
    )
    def test_footer_links_are_translated_and_feedback_is_only_in_finnish(
        self, app, lang, present, absent
    ):
        # when
        body = app.get(f"/{lang}/").body
        footer = body[body.index('id="block-traffic-footer"'):]
        footer = footer[: footer.index("</nav>")]

        # then
        assert all(text in footer for text in present)
        assert not any(text in footer for text in absent)


@pytest.mark.usefixtures("with_plugins")
class TestLanguageSpecificLinks:
    def test_privacy_policy_link_follows_the_language_in_the_header_and_footer(
        self, app, monkeypatch
    ):
        # given
        monkeypatch.setitem(PRIVACY_POLICY_URLS, "en", "https://en.example/privacy")

        # when
        english = app.get("/en/").body
        finnish = app.get("/fi/").body

        # then
        assert english.count('href="https://en.example/privacy"') == 2
        assert "https://en.example/privacy" not in finnish

    def test_footer_link_can_have_a_url_per_language(self, app):
        # given
        links = [
            {
                "title": "Example",
                "url": "https://fi.example",
                "urls": {"en": "https://en.example", "sv": ""},
            }
        ]

        # when
        rendered = {}
        for lang in ("fi", "en", "sv"):
            with app.flask_app.test_request_context(
                f"/{lang}/", environ_overrides={"CKAN_LANG": lang}
            ):
                rendered[lang] = toolkit.render_snippet(
                    "snippets/dt_footer/link_column.html", {"links": links}
                )

        # then
        assert 'href="https://fi.example"' in rendered["fi"]
        assert 'href="https://en.example"' in rendered["en"]
        assert 'href="https://fi.example"' in rendered["sv"]


@pytest.mark.usefixtures("with_plugins")
class TestFooterBrandingLink:
    @pytest.mark.parametrize("lang", ["fi", "en", "sv"])
    def test_logo_and_text_link_to_fintraffic_fi_in_the_current_language(self, app, lang):
        # when
        body = app.get(f"/{lang}/").body
        branding = body[body.index('id="footer-branding"'):]
        branding = branding[: branding.index('id="footer-divider"')]

        # then
        assert branding.count(f'href="https://www.fintraffic.fi/{lang}"') == 2
