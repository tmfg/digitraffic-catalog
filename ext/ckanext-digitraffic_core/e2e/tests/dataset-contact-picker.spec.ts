import { expect } from '@playwright/test';
import { Frequency } from "../../src/ts/model/frequency";
import { TOP_MOBILITY_THEMES } from "../../src/ts/model/mobility-theme";
import { RegionalCoverage } from "../../src/ts/model/regional-coverage";
import { getKnownUserOrThrow, test } from '../fixtures/users';
import { type ContactPoint, contactPointLabel, DatasetInfo } from "../models/dataset-info";
import { Organization } from "../models/organization";
import { NewDatasetPage, OrganizationCreationError } from "../page-object-models";
import { organization, organizationContacts } from "../testdata";
import { OrganizationEditorView } from "../user-views/organization-editor-view";
import { SysAdminView } from "../user-views/sys-admin-view";
import { addOrganizationContact, createOrganization } from "../user-views/mixins/organization";
import { isSuccessfulResponse } from "../user-views/mixins/util";
import { Identity } from '../users/identity-user';
import { createDataset } from "./dataset-flows";

const otherOrganization = new Organization("Test organization with own contact", "Second organisation for the contact picker tests");
const emptyOrganization = new Organization("Test organization without contacts", "Organisation that has no contacts");
const otherContact: ContactPoint = {
  type: 'http://www.w3.org/2006/vcard/ns#Organization',
  fullName: 'Other Organization Service',
  email: 'other-service@example.com',
};

function datasetInfo(title: string, contactPoints: ContactPoint[]): DatasetInfo {
  return new DatasetInfo(
    'public',
    title,
    Frequency.NEVER,
    new Set([RegionalCoverage.LAU_FI_005]),
    [Array.from(TOP_MOBILITY_THEMES)[0]!],
    'A dataset for the contact picker tests.',
    undefined,
    { contactPoints }
  );
}

async function ensureOrganization(sysAdmin: any, org: Organization) {
  const response = await createOrganization(sysAdmin, org);
  if (!isSuccessfulResponse(response)) {
    const { error } = response;
    if (!(error instanceof OrganizationCreationError && error.reasons.has("OrganizationAlreadyExists"))) {
      throw error;
    }
  }
}

test.describe.serial('Dataset contact-point picker', () => {
  test.use({
    identitiesToUse: [new Set([Identity.SysAdmin, Identity.OrganizationEditor]), { scope: 'test' }],
  });

  test('The picker follows the selected organisation and clears a choice that no longer fits', async ({ users }) => {
    const sysAdmin = getKnownUserOrThrow(users, Identity.SysAdmin);
    await ensureOrganization(sysAdmin, otherOrganization);
    await addOrganizationContact(sysAdmin, otherOrganization, otherContact, await sysAdmin.createNewPage('otherContact'));
    const newDatasetPage = (await (await SysAdminView.of(sysAdmin)).browseToNewDatasetPage()).getPOM<NewDatasetPage>();

    // when the test organisation is selected
    await newDatasetPage.selectOwnerOrganization(organization.name);

    // then only its contacts are offered
    await expect.poll(() => newDatasetPage.contactPointOptions(0)).toEqual(
      expect.arrayContaining([contactPointLabel(organizationContacts.minimal), contactPointLabel(organizationContacts.full)])
    );
    expect(await newDatasetPage.contactPointOptions(0)).not.toContain(contactPointLabel(otherContact));

    // when a contact is picked and the organisation changed
    await newDatasetPage.addContactPoint(organizationContacts.minimal, true);
    await newDatasetPage.selectOwnerOrganization(otherOrganization.name);

    // then the other organisation's contacts are offered and the choice is cleared
    await expect.poll(() => newDatasetPage.contactPointOptions(0)).toEqual([contactPointLabel(otherContact)]);
    await expect(await newDatasetPage.contactPointPicker(0)).toHaveValue('');
  });

  test('A contact-point panel added later offers a contact added after the form was opened', async ({ users }) => {
    const sysAdmin = getKnownUserOrThrow(users, Identity.SysAdmin);
    await ensureOrganization(sysAdmin, otherOrganization);
    const lateContact: ContactPoint = {
      type: 'http://www.w3.org/2006/vcard/ns#Organization',
      fullName: `Late Service ${Date.now()}`,
      email: `late-service-${Date.now()}@example.com`,
    };
    const newDatasetPage = (await (await SysAdminView.of(sysAdmin)).browseToNewDatasetPage()).getPOM<NewDatasetPage>();
    await newDatasetPage.selectOwnerOrganization(otherOrganization.name);

    // when a contact is added in another tab and then another contact-point panel is added
    await addOrganizationContact(sysAdmin, otherOrganization, lateContact, await sysAdmin.createNewPage('lateContact'));
    await newDatasetPage.addContactPointButton.click();

    // then the new panel offers the contact
    await expect.poll(() => newDatasetPage.contactPointOptions(1)).toContain(contactPointLabel(lateContact));
  });

  test('An organisation without contacts gets a notice with a link to its contacts for an admin', async ({ users }) => {
    const sysAdmin = getKnownUserOrThrow(users, Identity.SysAdmin);
    await ensureOrganization(sysAdmin, emptyOrganization);
    const newDatasetPage = (await (await SysAdminView.of(sysAdmin)).browseToNewDatasetPage()).getPOM<NewDatasetPage>();

    // when
    await newDatasetPage.selectOwnerOrganization(emptyOrganization.name);

    // then
    await expect(newDatasetPage.noContactsNotice(0)).toBeVisible();
    await expect(
      newDatasetPage.contactPointGroup.locator('[data-group-index="0"]').locator('a[href*="/organization/contacts/"]')
    ).toBeVisible();
  });

  test('Another contact-point panel gets a working picker, and the same contact twice is refused', async ({ users }) => {
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const newDatasetPage = (await (await OrganizationEditorView.of(editor)).browseToNewDatasetPage()).getPOM<NewDatasetPage>();

    // when the same contact is picked in two panels and the dataset saved
    await newDatasetPage.fillForm(
      datasetInfo(`Repeated contact ${Date.now()}`, [organizationContacts.full, organizationContacts.full])
    );
    await newDatasetPage.saveButton.click();

    // then the second panel reports it (the error summary at the top repeats it with the field label)
    await expect(
      newDatasetPage.contactPointGroup.locator('[data-group-index="1"] .error-block').getByText('Yhteystieto on jo valittu')
    ).toBeVisible();
    expect(await newDatasetPage.contactPointOptions(1)).toContain(contactPointLabel(organizationContacts.minimal));
  });

  test('Editing a saved draft preselects its linked contact', async ({ users }) => {
    const editor = getKnownUserOrThrow(users, Identity.OrganizationEditor);
    const { datasetId } = await createDataset(editor, datasetInfo(`Preselected contact ${Date.now()}`, [organizationContacts.full]));
    const page = await editor.createNewPage('editDatasetContact');

    // when
    await page.goto(`/dataset/edit/${datasetId}`);

    // then
    await expect(page.locator('select[name="contact_point-0-organization_contact"] option:checked'))
      .toHaveText(contactPointLabel(organizationContacts.full));
  });
});
