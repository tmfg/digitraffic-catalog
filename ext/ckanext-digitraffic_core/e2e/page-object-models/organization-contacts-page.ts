import type { Locator, Page } from "@playwright/test";
import { type ContactPoint, contactPointLabel } from "../models/dataset-info";
import { Organization } from "../models/organization";
import { BasePage, type JSLoadedInterface } from "./base";
import { setPom, URL } from "./pages-controller";
import { pathParameterURL, urlify } from "./util";

/**
 * The organisation's Contacts tab: the list of its organisation contacts and their add, edit and
 * delete forms. Only organisation admins and sysadmins reach it.
 */
export class OrganizationContactsPage extends BasePage implements JSLoadedInterface<OrganizationContactsPage> {
  readonly organization: Organization
  readonly pageUrl: string
  readonly contactsList: Locator
  readonly addContactButton: Locator
  readonly emptyNotice: Locator
  readonly errorMessages: Locator
  readonly privacyHint: Locator

  constructor(page: Page, organization: Organization) {
    super(page, [page.getByRole('heading', { name: 'Yhteystiedot' })]);
    this.organization = organization
    this.pageUrl = pathParameterURL(URL.OrganizationContacts, { name: urlify(organization.name) })
    this.contactsList = this.mainContent.locator('.organization-contacts')
    this.addContactButton = this.mainContent.getByRole('link', { name: 'Lisää yhteystieto' })
    this.emptyNotice = this.mainContent.getByText('Ei vielä yhteystietoja')
    this.errorMessages = this.mainContent.locator('.error-explanation, .error-block')
    this.privacyHint = this.mainContent.locator('.organization-contact-privacy')
  }

  async goto(): Promise<OrganizationContactsPage> {
    await this.page.goto(this.pageUrl);
    return this;
  }

  async ensurePageJsLoaded<OrganizationContactsPage>(): Promise<OrganizationContactsPage> {
    await this.page.waitForLoadState('networkidle');
    return this as unknown as OrganizationContactsPage;
  }

  contactRow(contactPoint: ContactPoint): Locator {
    return this.contactsList.locator('.organization-contact').filter({ hasText: contactPoint.email })
  }

  async listedEmails(): Promise<string[]> {
    return await this.contactsList.locator('.organization-contact [data-field="has_email"]').allTextContents()
  }

  async addContact(contactPoint: ContactPoint): Promise<void> {
    await this.addContactButton.click()
    await this.fillContactForm(contactPoint)
    await this.page.getByRole('button', { name: 'Tallenna' }).click()
  }

  async editContact(current: ContactPoint, changed: ContactPoint): Promise<void> {
    await this.contactRow(current).getByRole('link', { name: 'Muokkaa' }).click()
    await this.fillContactForm(changed)
    await this.page.getByRole('button', { name: 'Tallenna' }).click()
  }

  /**
   * Delete a contact through its confirm page; returns the refusal message when datasets still link it.
   */
  async deleteContact(contactPoint: ContactPoint): Promise<string | undefined> {
    await this.contactRow(contactPoint).getByRole('link', { name: 'Poista' }).click()
    await this.page.getByRole('button', { name: 'Poista' }).click()
    // Either the refusal is rendered or the browser returns to the contacts list.
    await this.errorMessages.or(this.contactsList).or(this.emptyNotice).first().waitFor()
    if (await this.errorMessages.count() > 0) {
      return await this.errorMessages.first().innerText()
    }
    return undefined
  }

  refusalDatasetLink(datasetId: string): Locator {
    return this.errorMessages.locator(`a[href$="/dataset/${datasetId}"]`)
  }

  async openNewContactForm(): Promise<void> {
    await this.addContactButton.click()
  }

  async chooseContactType(type: string): Promise<void> {
    await this.mainContent.locator('form').getByLabel('Yhteystiedon tyyppi').selectOption(type)
  }

  private async fillContactForm(contactPoint: ContactPoint): Promise<void> {
    const form = this.mainContent.locator('form')
    await this.chooseContactType(contactPoint.type)
    if (contactPoint.affiliation) {
      await form.getByLabel('Taustaorganisaatio').selectOption({ label: contactPoint.affiliation })
    }
    await form.getByLabel('Nimi').fill(contactPoint.fullName)
    await form.getByLabel('Sähköposti').fill(contactPoint.email)
    await form.getByLabel('Puhelinnumero').fill(contactPoint.telephone ?? '')
    await form.getByLabel('Verkkosivu').fill(contactPoint.url ?? '')
    await form.getByLabel('Katuosoite').fill(contactPoint.streetAddress ?? '')
    await form.getByLabel('Kaupunki').fill(contactPoint.locality ?? '')
    await form.getByLabel('Postinumero').fill(contactPoint.postalCode ?? '')
    await form.getByLabel('Alue').fill(contactPoint.region ?? '')
    if (contactPoint.countryName) {
      await form.getByLabel('Maa').selectOption({ label: contactPoint.countryName })
    }
  }

  static labelOf(contactPoint: ContactPoint): string {
    return contactPointLabel(contactPoint)
  }
}

setPom(URL.OrganizationContacts, OrganizationContactsPage)
