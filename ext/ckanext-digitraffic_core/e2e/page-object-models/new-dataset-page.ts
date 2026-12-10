import type { Locator, Page } from "@playwright/test";
import { georeferencingMethodLabels } from "../../src/ts/model/georeferencing-method";
import { languageLabels } from "../../src/ts/model/language";
import { themeLabels } from "../../src/ts/model/theme";
import { networkCoverageLabels } from "../../src/ts/model/network-coverage";
import { intendedInformationServiceLabels } from "../../src/ts/model/intended-information-service";
import { regionalCoverageLabels } from "../../src/ts/model/regional-coverage";
import { transportModeLabels } from "../../src/ts/model/transport-mode";
import { MOBILITY_THEME_LABELS } from "../../src/ts/model/mobility-theme";
import {
    type Assessment,
    type ContactPoint,
    contactPointLabel,
    type DatasetInfo,
    type RightsHolder
} from '../models/dataset-info';
import { BasePage, type JSLoadedInterface } from './base';
import { NewResourcePage } from "./new-resource-page";
import { setPom, URL } from "./pages-controller";
import { dateToDateAndTimeString, getNewestRepeatingFieldGroupIndex, getRepeatingFieldGropField, gotoNewPage } from "./util";

export class NewDatasetPage extends BasePage implements JSLoadedInterface<NewDatasetPage> {
  readonly visibilityFields: Locator
  readonly visibilityFieldPublic: Locator
  readonly visibilityFieldPrivate: Locator
  readonly titleField: Locator
  readonly frequencyField: Locator
  readonly regionalCoverageField: Locator
  readonly dataContentCategoryField: Locator
  readonly descriptionField: Locator
  readonly saveButton: Locator
  readonly dataContentSubCategoryField: Locator
  readonly themeField: Locator
  readonly transportModeField: Locator
  readonly startDateField: Locator
  readonly startTimeField: Locator
  readonly endDateField: Locator
  readonly endTimeField: Locator
  readonly additionalInformationGroup: Locator
  readonly generallInformationGroup: Locator
  readonly ianaTimezoneField: Locator
  readonly addContactPointButton: Locator
  readonly versionField: Locator
  readonly versionNotesField: Locator
  readonly assessmentDateField: Locator
  readonly assessmentResultField: Locator
  readonly languageField: Locator
  readonly georeferencingMethodField: Locator
  readonly networkCoverageField: Locator
  readonly spatialReferenceSystemField: Locator
  readonly intendedInformationServiceField: Locator
  readonly urlToQualityDescriptionField: Locator
  readonly relatedDatasetField: Locator
  readonly addRightsHolderButton: Locator
  readonly contactPointGroup: Locator;
  readonly rightsHolderGroup: Locator;

  constructor(page: Page) {
    super(page, [page.getByRole('heading', { name: 'Yleiset' }), page.getByRole('heading', { name: 'Versiointi' })]);
    this.visibilityFields = page.locator('.control-group:has([for="field-private"])');
    this.visibilityFieldPublic = this.visibilityFields.getByLabel('Julkinen');
    this.visibilityFieldPrivate = this.visibilityFields.getByLabel('Organisaation jäsenille');
    this.titleField = page.getByLabel('Nimike englanniksi')
    this.frequencyField = page.getByLabel('* Päivitysten tiheys');
    this.regionalCoverageField = page.locator('#field-spatial').getByRole('combobox');
    this.dataContentCategoryField = page.locator('#field-mobility_theme').getByRole('combobox');
    this.descriptionField = page.getByLabel('Kuvaus englanniksi');
    this.saveButton = page.getByRole('button', { name: 'Seuraava: Lisää dataa' });
    this.dataContentSubCategoryField = page.locator('#field-mobility_theme_sub').getByRole('combobox');
    this.themeField = page.locator('#field-theme').getByRole('combobox');
    this.transportModeField = page.locator('#field-transport_mode').getByRole('combobox');
    this.startDateField = page.getByLabel('Alkamisaika');
    this.startTimeField = page.locator('.datetime-row', { has: this.startDateField }).getByLabel('Kellonaika');
    this.endDateField = page.getByLabel('Päättymisaika');
    this.endTimeField = page.locator('.datetime-row', { has: this.endDateField }).getByLabel('Kellonaika');
    this.ianaTimezoneField = page.getByLabel('Aikavyöhyke').filter({ visible: true });
    this.additionalInformationGroup = page.locator(
      '.field-group',
      { has: page.getByRole('heading', { name: 'Lisätiedot' }) })
    this.generallInformationGroup = page.locator(
      '.field-group',
      { has: page.getByRole('heading', { name: 'Yleiset' }) })
    this.contactPointGroup = page.locator('.field-group')
      .filter({ has: page.getByRole('heading', { name: 'Yhteyspisteet' }) })
    this.addContactPointButton = this.contactPointGroup.getByRole('link', { name: 'Lisää' });
    this.versionField = page.getByLabel('Tietoaineiston versio');
    this.versionNotesField = page.getByLabel('Version tiedot englanniksi');
    this.assessmentDateField = page.getByLabel('Arvion päivämäärä');
    this.assessmentResultField = page.getByLabel('Arvion tulos');
    this.languageField = page.locator('#field-language').getByRole('combobox');
    this.georeferencingMethodField = page.locator('#field-georeferencing_method').getByRole('combobox');
    this.networkCoverageField = page.locator('#field-network_coverage').getByRole('combobox');
    this.spatialReferenceSystemField = page.locator('fieldset[name="conforms_to"]');
    this.intendedInformationServiceField = page.locator('#field-intended_information_service').getByRole('combobox');
    this.urlToQualityDescriptionField = page.locator('fieldset[name="quality_description"]');
    this.relatedDatasetField = page.locator('#field-related_resource').getByRole('combobox');
    this.rightsHolderGroup = page.locator(
      '.field-group',
      { has: page.getByRole('heading', { name: 'Oikeuksien haltijat' }) })
    this.addRightsHolderButton = this.rightsHolderGroup
      .getByRole('link', { name: 'Lisää' });
  }

  async goto(): Promise<NewDatasetPage> {
    await this.page.goto(URL.NewDataset);
    await this.assertPage();
    return this;
  }

  async getDatasetInfo(): Promise<DatasetInfo> {
    throw new Error("Method not implemented");
  }

  async ensurePageJsLoaded<NewDatasetPage>(): Promise<NewDatasetPage> {
    await this.page.waitForLoadState("networkidle");

    await this.page.waitForFunction(() => {
      return customElements.get("fds-dropdown") !== undefined;
    });

    const count = await this.page.locator("fds-dropdown").count();
    await Promise.all(
      Array.from({ length: count }, (_, i) =>
        this.page.locator("fds-dropdown").nth(i).waitFor({ state: "attached" })
      )
    );

    return this as unknown as NewDatasetPage;
  }

  async fillForm(datasetInfo: DatasetInfo) {
    if (datasetInfo.visibility === "public") {
      await this.visibilityFieldPublic.check();
    }
    if (datasetInfo.visibility === "private") {
      await this.visibilityFieldPrivate.check();
    }
    await this.titleField.fill(datasetInfo.title)
    await this.frequencyField.selectOption(datasetInfo.frequency)
    for (const iri of datasetInfo.regionalCoverage) {
      await this.addRegionalCoverage(regionalCoverageLabels[iri]);
    }
    for (const category of datasetInfo.dataContentCategory) {
      await this.addMobilityTheme(this.dataContentCategoryField, MOBILITY_THEME_LABELS[category].fi);
    }
    await this.descriptionField.fill(datasetInfo.description)
    for (const subCategory of datasetInfo.optionalValues?.dataContentSubCategory ?? []) {
      await this.addMobilityTheme(this.dataContentSubCategoryField, MOBILITY_THEME_LABELS[subCategory].fi);
    }
    if (datasetInfo.optionalValues?.theme) {
      for (const theme of datasetInfo.optionalValues.theme) {
        await this.addTheme(themeLabels[theme]);
      }
    }
    if (datasetInfo.optionalValues?.transportMode) {
      for (const transportMode of datasetInfo.optionalValues.transportMode) {
        await this.addTransportMode(transportModeLabels[transportMode]);
      }
    }
    if (datasetInfo.optionalValues?.startTimestamp) {
      const { date, time } = dateToDateAndTimeString(datasetInfo.optionalValues.startTimestamp);
      await this.startDateField.fill(date);
      await this.startTimeField.fill(time);
    }
    if (datasetInfo.optionalValues?.endTimestamp) {
      const { date, time } = dateToDateAndTimeString(datasetInfo.optionalValues.endTimestamp);
      await this.endDateField.fill(date);
      await this.endTimeField.fill(time);
    }
    if (datasetInfo.optionalValues?.ianaTimezone) {
      await this.ianaTimezoneField.selectOption(datasetInfo.optionalValues.ianaTimezone);
    }
    if (datasetInfo.optionalValues?.contactPoints) {
      for (const [i, contactPoint] of datasetInfo.optionalValues.contactPoints.entries()) {
        // The form opens with one empty contact point block
        await this.addContactPoint(contactPoint, i === 0);
      }
    }
    if (datasetInfo.optionalValues?.version) {
      await this.versionField.fill(datasetInfo.optionalValues.version);
    }
    if (datasetInfo.optionalValues?.versionNotes) {
      await this.versionNotesField.fill(datasetInfo.optionalValues.versionNotes);
    }
    if (datasetInfo.optionalValues?.assessment) {
      await this.fillAssessment(datasetInfo.optionalValues.assessment);
    }
    if (datasetInfo.optionalValues?.language) {
      for (const language of datasetInfo.optionalValues.language) {
        await this.addLanguage(languageLabels[language]);
      }
    }
    if (datasetInfo.optionalValues?.georeferencingMethod) {
      for (const georeferencingMethod of datasetInfo.optionalValues.georeferencingMethod) {
        await this.addGeoreferencingMethod(georeferencingMethodLabels[georeferencingMethod]);
      }
    }
    if (datasetInfo.optionalValues?.networkCoverage) {
      for (const networkCoverage of datasetInfo.optionalValues.networkCoverage) {
        await this.addNetworkCoverage(networkCoverageLabels[networkCoverage]);
      }
    }
    if (datasetInfo.optionalValues?.spatialReferenceSystem) {
      for (const [index, spatialReferenceSystem] of datasetInfo.optionalValues.spatialReferenceSystem.entries()) {
        if (index > 0) {
          await this.spatialReferenceSystemField.locator('a.btn-link').click();
        }
        await this.spatialReferenceSystemField.locator('input').last().fill(spatialReferenceSystem.toString());
      }
    }
    if (datasetInfo.optionalValues?.intendedInformationService) {
      for (const intendedInformationService of datasetInfo.optionalValues.intendedInformationService) {
        await this.addIntendedInformationService(intendedInformationServiceLabels[intendedInformationService]);
      }
    }
    if (datasetInfo.optionalValues?.urlToQualityDescription) {
      for (const [index, urlToQualityDescription] of datasetInfo.optionalValues.urlToQualityDescription.entries()) {
        if (index > 0) {
          await this.urlToQualityDescriptionField.locator('a.btn-link').click();
        }
        await this.urlToQualityDescriptionField.locator('input').last().fill(urlToQualityDescription);
      }
    }
    if (datasetInfo.optionalValues?.relatedDatasets) {
      for (const relatedDataset of datasetInfo.optionalValues.relatedDatasets) {
        await this.addRelatedDataset(relatedDataset);
      }
    }
    if (datasetInfo.optionalValues?.rightsHolders) {
      for (const rightsHolder of datasetInfo.optionalValues.rightsHolders) {
        await this.addRightsHolder(rightsHolder);
      }
    }
  }

  async addContactPoint(contactPoint: ContactPoint, fillOpenBlock = false): Promise<void> {
    if (!fillOpenBlock) {
      await this.addContactPointButton.click();
    }
    const newContactPointIndex = await getNewestRepeatingFieldGroupIndex(this.contactPointGroup)
    await (await this.contactPointPicker(newContactPointIndex)).selectOption({ label: contactPointLabel(contactPoint) });
  }

  async contactPointPicker(index: number): Promise<Locator> {
    return await getRepeatingFieldGropField(this.contactPointGroup, index, 'Yhteystieto');
  }

  /**
   * The labels of the contacts the picker currently offers (the selected organisation's).
   */
  async contactPointOptions(index: number): Promise<string[]> {
    const picker = await this.contactPointPicker(index);
    // Chromium reports options as zero-size, so no visibility filter.
    return (await picker.locator('option:not([value=""])').allTextContents()).map(label => label.trim());
  }

  noContactsNotice(index: number): Locator {
    return this.contactPointGroup.locator(`[data-group-index="${index}"]`).getByText('Organisaatiolla ei ole vielä yhteystietoja');
  }

  async selectOwnerOrganization(organizationName: string): Promise<void> {
    await this.page.getByLabel('* Organisaatio').selectOption({ label: organizationName });
  }

  async fillAssessment(assessment: Assessment): Promise<void> {
    if (assessment.date) {
      const { date } = dateToDateAndTimeString(assessment.date);
      await this.assessmentDateField.fill(date);
    }
    if (assessment.urlToResult) {
      await this.assessmentResultField.fill(assessment.urlToResult);
    }
  }

  async addRightsHolder(rightsHolder: RightsHolder): Promise<void> {
    await this.addRightsHolderButton.click();
    const newRightsHolderIndex = await getNewestRepeatingFieldGroupIndex(this.rightsHolderGroup);
    await (await getRepeatingFieldGropField(this.rightsHolderGroup, newRightsHolderIndex, '* Organisaatio')).selectOption({ label: rightsHolder.organization });
  }

  async addRelatedDataset(relatedDataset: string): Promise<void> {
    await this.relatedDatasetField.click();
    // Might have more than just one option with the same name
    for (const datasetOption of await this.additionalInformationGroup.locator("span.label").filter({ hasText: relatedDataset }).all()) {
      await datasetOption.click();
    }
    await this.relatedDatasetField.click();
  }

  async addTransportMode(transportMode: string): Promise<void> {
    await this.transportModeField.click();
    const transportModeOption = await this.generallInformationGroup.locator("span.label").filter({ hasText: new RegExp(`^${transportMode}$`) })
    await transportModeOption.click();
    await this.transportModeField.click();
  }

  async addMobilityTheme(field: Locator, label: string): Promise<void> {
    await field.click();
    await this.page.getByRole('listbox', { name: 'options' }).getByText(label, { exact: true }).click();
    await field.click();
  }

  async addGeoreferencingMethod(georeferencingMethod: string): Promise<void> {
    await this.georeferencingMethodField.click();
    // Several multiselects share option labels (e.g. "Muu"), so only look at the open dropdown
    await this.page.getByRole('listbox', { name: 'options' }).getByText(georeferencingMethod, { exact: true }).click();
    await this.georeferencingMethodField.click();
  }

  async addTheme(theme: string): Promise<void> {
    await this.themeField.click();
    await this.page.getByRole('listbox', { name: 'options' }).getByText(theme, { exact: true }).click();
    await this.themeField.click();
  }

  async addLanguage(language: string): Promise<void> {
    await this.languageField.click();
    await this.page.getByRole('listbox', { name: 'options' }).getByText(language, { exact: true }).click();
    await this.languageField.click();
  }

  async addNetworkCoverage(networkCoverage: string): Promise<void> {
    await this.networkCoverageField.click();
    await this.page.getByRole('listbox', { name: 'options' }).getByText(networkCoverage, { exact: true }).click();
    await this.networkCoverageField.click();
  }

  async addIntendedInformationService(intendedInformationService: string): Promise<void> {
    await this.intendedInformationServiceField.click();
    await this.page.getByRole('listbox', { name: 'options' }).getByText(intendedInformationService, { exact: true }).click();
    await this.intendedInformationServiceField.click();
  }

  async addRegionalCoverage(location: string): Promise<void> {
    await this.regionalCoverageField.click();
    const locationOption = await this.generallInformationGroup.locator("span.label").filter({ hasText: new RegExp(`^${location}$`) })
    await locationOption.click();
    await this.regionalCoverageField.click();
  }


  async setDatasetInfo(datasetInfo: DatasetInfo): Promise<NewResourcePage> {
    await this.fillForm(datasetInfo);
    return await this.saveDataset();
  }

  async saveDataset(): Promise<NewResourcePage> {
    return await gotoNewPage<NewResourcePage>(
      this.page,
      URL.NewResource,
      async (newResourcePOM) => {
        await this.saveButton.click();
        const isSaveSuccessful = await newResourcePOM.isAtPage();
        if (!isSaveSuccessful) {
          throw new Error("Couldn't save the dataset information");
        }
        const url = this.page.url();
        const datasetIdMatch = url.match(/dataset\/([0-9a-fA-F-]+)/);
        if (!datasetIdMatch || datasetIdMatch.length < 2) {
          throw new Error("Couldn't extract dataset ID from the URL");
        }
        console.log(`Dataset ID: ${datasetIdMatch[1]}`);
        newResourcePOM.setDatasetId(datasetIdMatch[1] as string);
      },
    );
  }

}

setPom(URL.NewDataset, NewDatasetPage);
