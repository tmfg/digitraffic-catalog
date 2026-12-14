import { expect, type Page } from '@playwright/test';
import { FileFormat } from "../../src/ts/model/file-format";
import { Frequency } from "../../src/ts/model/frequency";
import { MobilityDataStandard } from "../../src/ts/model/mobility-data-standard";
import { TOP_MOBILITY_THEMES } from "../../src/ts/model/mobility-theme";
import { RegionalCoverage } from "../../src/ts/model/regional-coverage";
import { RightsType } from "../../src/ts/model/rights-type";
import { getKnownUserOrThrow, test } from '../fixtures/users';
import { type ContactPoint, DatasetInfo, ORGANIZATION_CONTACT, PERSON_CONTACT } from "../models/dataset-info";
import { ResourceInfo } from "../models/resource-info";
import { URL } from "../page-object-models/pages-controller";
import { pathParameterURL, urlify } from "../page-object-models/util";
import { organization } from "../testdata";
import { gotoOrganizationContactsPage } from "../user-views/mixins/organization";
import { Identity } from '../users/identity-user';
import { createDataset } from "./dataset-flows";

const run = Date.now();

function contact(name: string, extra: Partial<ContactPoint> = {}): ContactPoint {
  return {
    type: ORGANIZATION_CONTACT,
    fullName: `${name} ${run}`,
    email: `${name.toLowerCase().replace(/ /g, '-')}-${run}@example.com`,
    ...extra,
  };
}

function datasetLinking(title: string, contactPoint: ContactPoint): DatasetInfo {
  return new DatasetInfo(
    'public',
    `${title} ${run}`,
    Frequency.NEVER,
    new Set([RegionalCoverage.LAU_FI_005]),
    [Array.from(TOP_MOBILITY_THEMES)[0]!],
    'A dataset linking an organisation contact.',
    undefined,
    { contactPoints: [contactPoint] }
  );
}

async function anonymousPage(browser: { newContext: () => Promise<{ newPage: () => Promise<Page> }> }): Promise<Page> {
  return await (await browser.newContext()).newPage();
}

test.describe.serial('Organisation contacts', () => {
  test.use({
    identitiesToUse: [new Set([Identity.OrganizationAdmin, Identity.OrganizationEditor]), { scope: 'test' }],
  });

  test('An organisation admin adds, edits and deletes a contact', async ({ users }) => {
    const admin = getKnownUserOrThrow(users, Identity.OrganizationAdmin);
    const page = await admin.createNewPage('organizationContacts');
    const added = contact('Asiakaspalvelu', {
      telephone: '+358401234567',
      url: 'https://example.com/contact',
      streetAddress: 'Testikatu 1',
      locality: 'Helsinki',
      postalCode: '00100',
      region: 'Uusimaa',
      countryName: 'Suomi',
    });

    // given the Contacts tab of the organisation
    let contactsPage = await gotoOrganizationContactsPage(admin, organization, page);

    // when a contact is added, then it is listed
    await contactsPage.addContact(added);
    await expect(contactsPage.contactRow(added)).toBeVisible();

    // when it is edited, then the list shows the new values
    const edited = { ...added, email: `edited-${run}@example.com` };
    await contactsPage.editContact(added, edited);
    await expect(contactsPage.contactRow(edited)).toBeVisible();

    // when the same contact is added again in other letter case, then it is refused
    await contactsPage.addContact({ ...edited, fullName: edited.fullName.toUpperCase(), email: edited.email.toUpperCase() });
    await expect(contactsPage.errorMessages.first()).toBeVisible();
    contactsPage = await gotoOrganizationContactsPage(admin, organization, page);
    expect((await contactsPage.listedEmails()).filter(email => email.toLowerCase() === edited.email)).toHaveLength(1);

    // when the unlinked contact is deleted, then it is gone
    expect(await contactsPage.deleteContact(edited)).toBeUndefined();
    await expect(contactsPage.contactRow(edited)).toHaveCount(0);
  });

  test('A contact a dataset links cannot be deleted and the dataset is linked from the refusal', async ({ users }) => {
    const admin = getKnownUserOrThrow(users, Identity.OrganizationAdmin);
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const linked = contact('Linkitetty');
    const page = await admin.createNewPage('linkedContact');
    await (await gotoOrganizationContactsPage(admin, organization, page)).addContact(linked);
    const { datasetId } = await createDataset(editor, datasetLinking('Linking dataset', linked));

    // when
    const contactsPage = await gotoOrganizationContactsPage(admin, organization, page);
    const refusal = await contactsPage.deleteContact(linked);

    // then
    expect(refusal).toBeDefined();
    await contactsPage.refusalDatasetLink(datasetId).click();
    await expect(page).toHaveURL(new RegExp(`/dataset/${datasetId}$`));
  });

  test('A person contact shows the privacy hint and is published with their affiliation', async ({ users }) => {
    const admin = getKnownUserOrThrow(users, Identity.OrganizationAdmin);
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const person = contact('Konsultti', { type: PERSON_CONTACT, affiliation: organization.name });
    const page = await admin.createNewPage('personContact');
    const contactsPage = await gotoOrganizationContactsPage(admin, organization, page);

    // given the add form: the privacy hint is shown for a person only
    await contactsPage.openNewContactForm();
    await expect(contactsPage.privacyHint).toBeHidden();
    await contactsPage.chooseContactType(PERSON_CONTACT);
    await expect(contactsPage.privacyHint).toBeVisible();

    // when the person is added and linked by a dataset
    await (await gotoOrganizationContactsPage(admin, organization, page)).addContact(person);
    const { datasetUrl } = await createDataset(editor, datasetLinking('Person contact dataset', person));

    // then the dataset page shows the person and their affiliation
    await page.goto(datasetUrl);
    await expect(page.locator('#content').getByText(person.email)).toBeVisible();
    await expect(page.locator('#content dt:has-text("Taustaorganisaatio") + dd')).toHaveText(organization.name);
  });

  test('An editor has no Contacts page', async ({ users }) => {
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const page = await editor.createNewPage('editorContacts');

    // when
    const response = await page.goto(pathParameterURL(URL.OrganizationContacts, { name: urlify(organization.name) }));

    // then
    expect(response?.status()).toBe(403);
  });

  test('Editing a linked contact changes the dataset page without saving the dataset', async ({ users }) => {
    const admin = getKnownUserOrThrow(users, Identity.OrganizationAdmin);
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const linked = contact('Muuttuva');
    const page = await admin.createNewPage('changingContact');
    await (await gotoOrganizationContactsPage(admin, organization, page)).addContact(linked);
    const { datasetUrl } = await createDataset(editor, datasetLinking('Changing contact dataset', linked));

    // when
    const changed = { ...linked, email: `changed-${run}@example.com` };
    await (await gotoOrganizationContactsPage(admin, organization, page)).editContact(linked, changed);

    // then
    await page.goto(datasetUrl);
    // #content leaves out the debug toolbar, which lists the template variables in CI.
    await expect(page.locator('#content').getByText(changed.email)).toBeVisible();
    await expect(page.locator('#content').getByText(linked.email)).toHaveCount(0);
  });

  test('Only linked contacts are public, and only on dataset pages', async ({ users, browser }) => {
    const admin = getKnownUserOrThrow(users, Identity.OrganizationAdmin);
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const linked = contact('Julkinen');
    const unlinked = contact('Sisainen');
    const page = await admin.createNewPage('publicContacts');
    const contactsPage = await gotoOrganizationContactsPage(admin, organization, page);
    await contactsPage.addContact(linked);
    await contactsPage.addContact(unlinked);
    // A resource publishes the dataset: a draft is not visible to an anonymous reader.
    const resource = new ResourceInfo(
      'https://example.com/data.csv',
      FileFormat.FORMAT_CSV,
      MobilityDataStandard.DATEX_II,
      [RightsType.LICENCE_PROVIDED],
    );
    const { datasetUrl } = await createDataset(editor, datasetLinking('Public contact dataset', linked), resource);

    // when
    const visitor = await anonymousPage(browser);
    await visitor.goto(datasetUrl);

    // then
    await expect(visitor.locator('#content').getByText(linked.email)).toBeVisible();
    for (const url of [
      pathParameterURL(URL.Organization, { name: urlify(organization.name) }),
      `/organization/about/${urlify(organization.name)}`,
    ]) {
      await visitor.goto(url);
      await expect(visitor.locator('#content').getByText(linked.email)).toHaveCount(0);
      await expect(visitor.locator('#content').getByText(unlinked.email)).toHaveCount(0);
    }
  });
});
