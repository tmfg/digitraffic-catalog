import { TZDate } from "@date-fns/tz";
import type { Locator, Page } from "@playwright/test";
import { labelToFrequency } from "../../src/ts/model/frequency";
import { type GeoreferencingMethod, georeferencingMethodLabels } from "../../src/ts/model/georeferencing-method";
import { type IntendedInformationService, intendedInformationServiceLabels } from "../../src/ts/model/intended-information-service";
import { type Language, languageLabels } from "../../src/ts/model/language";
import {
    MOBILITY_THEME_LABELS,
    SUB_MOBILITY_THEMES,
    type SUB_MOBILITY_THEMES_T,
    TOP_MOBILITY_THEMES,
    type TOP_MOBILITY_THEMES_T
} from "../../src/ts/model/mobility-theme";
import { type NetworkCoverage, networkCoverageLabels } from "../../src/ts/model/network-coverage";
import { labelToRegionalCoverage, RegionalCoverage } from "../../src/ts/model/regional-coverage";
import { type Theme, themeLabels } from "../../src/ts/model/theme";
import { labelToTransportMode } from "../../src/ts/model/transport-mode";
import { DatasetInfo, ORGANIZATION_CONTACT, PERSON_CONTACT, type Assessment, type ContactPoint, type OptionalDatasetInfoValues, type RightsHolder, type Visibility } from "../models/dataset-info";
import { isVisible } from "../util";
import { BasePage } from "./base";
import { setPom, URL } from "./pages-controller";
import { pathParameterURL, urlify } from "./util";

// The dataset page shows one theme as plain text and several as list items
async function readMobilityThemes<T extends TOP_MOBILITY_THEMES_T | SUB_MOBILITY_THEMES_T>(cell: Locator, themes: Set<T>): Promise<T[]> {
  const items = await cell.locator('li').allInnerTexts();
  const labels = items.length > 0 ? items : [await cell.innerText()];
  return labels
    .map(label => label.trim())
    .filter(label => label)
    .map(label => Array.from(themes).find(theme => MOBILITY_THEME_LABELS[theme].fi === label))
    .filter((theme): theme is T => theme !== undefined);
}

export class DatasetPage extends BasePage {
  readonly datasetId: string
  readonly pageUrl: string
  readonly ttlLink: Locator
  readonly datasetMainContent: Locator
  readonly metadataTable: Locator
  readonly visibilityBadge: Locator
  readonly title: Locator
  readonly frequency: Locator
  readonly regionalCoverage: Locator
  readonly dataContentCategory: Locator
  readonly description: Locator
  readonly dataContentSubCategory: Locator
  readonly theme: Locator
  readonly transportMode: Locator
  readonly startTimestamp: Locator
  readonly endTimestamp: Locator
  readonly contactPoints: Locator
  readonly version: Locator
  readonly versionNotes: Locator
  readonly assessment: Locator
  readonly language: Locator
  readonly georeferencingMethod: Locator
  readonly networkCoverage: Locator
  readonly spatialReferenceSystem: Locator
  readonly intendedInformationService: Locator
  readonly urlToQualityDescription: Locator
  readonly relatedDatasets: Locator
  readonly isReferencedBy: Locator
  readonly rightsHolders: Locator

  constructor(page: Page, datasetId: string) {
    super(page, [page.getByRole('heading', { name: 'RDF-metatiedot' })]);
    this.datasetId = datasetId;
    this.pageUrl = urlify(pathParameterURL(URL.Dataset, { 'datasetId': datasetId }));
    this.ttlLink = this.page.getByRole('link', { name: 'TTL-muoto' });
    this.datasetMainContent = this.mainContent.getByRole('article').locator('.module-content')
    this.metadataTable = this.datasetMainContent.locator('.additional-info table');
    this.visibilityBadge = this.datasetMainContent.locator('.badge')
    this.title = this.datasetMainContent.getByRole('heading', { level: 1 });
    this.frequency = this.getMetadataTableRowLocator('Päivitysten tiheys');
    this.regionalCoverage = this.getMetadataTableRowLocator('Alueellinen kattavuus');
    this.dataContentCategory = this.getMetadataTableRowLocator('Kategoria');
    this.description = this.metadataTable.locator('tr:has(th:text("Kuvaus"))').first().locator('td');
    this.dataContentSubCategory = this.getMetadataTableRowLocator('Alakategoria');
    this.theme = this.getMetadataTableRowLocator('Aihe');
    this.transportMode = this.getMetadataTableRowLocator('Liikennemuoto');
    this.startTimestamp = this.getMetadataTableRowLocator('Alkamisaika');
    this.endTimestamp = this.getMetadataTableRowLocator('Päättymisaika');
    this.contactPoints = this.getMetadataTableRowLocator('Yhteyspiste');
    this.version = this.getMetadataTableRowLocator('Tietoaineiston versio');
    this.versionNotes = this.getMetadataTableRowLocator('Version tiedot');
    this.assessment = this.getMetadataTableRowLocator('Arvio');
    this.language = this.getMetadataTableRowLocator('Kieli');
    this.georeferencingMethod = this.getMetadataTableRowLocator('Georeferointitapa');
    this.networkCoverage = this.getMetadataTableRowLocator('Liikenneverkko');
    this.spatialReferenceSystem = this.getMetadataTableRowLocator('Paikkaviittausjärjestelmä');
    this.intendedInformationService = this.getMetadataTableRowLocator('Hyödyntävä tietopalvelu');
    this.urlToQualityDescription = this.getMetadataTableRowLocator('Julkaisijan kuvaus laadusta');
    this.relatedDatasets = this.getMetadataTableRowLocator('Liittyvä tietoaineisto');
    this.isReferencedBy = this.getMetadataTableRowLocator('Viittaukset muista aineistoista');
    this.rightsHolders = this.getMetadataTableRowLocator('Oikeuksien haltija');
  }

  private getMetadataTableRowLocator(rowName: string): Locator {
    // Create a regex that matches the row name with optional whitespace around it
    // The `exact` keyword in `getByRole` does not work for this case, so we use a regex
    const exactNameRegex = new RegExp(`(?<![a-öA-Ö]+)[\s\n\t\r]?${rowName}[\s\n\t\r]?(?![a-öA-Ö]+)`, 'i');
    const row = this.metadataTable.getByRole('row', { name: exactNameRegex });
    return row.locator('td');
  }

  async goto(): Promise<DatasetPage> {
    await this.page.goto(this.pageUrl);
    await this.assertPage();
    return this;
  }

  async openRDFTurtleToNewPage(): Promise<void> {
    await this.ttlLink.click();
    // RDF is opened in a new page, so we need to wait for the new page to load
    await this.page.waitForTimeout(1000)
  }

  async getDatasetInfo(): Promise<DatasetInfo> {
    try {
      // Helper function to safely get text content with trimming
      const getTextContent = async (locator: Locator, fieldName: string): Promise<string> => {
        try {
          const text = await locator.textContent();
          console.log(`${fieldName}: "${text}"`);
          return text?.trim() || '';
        } catch (error) {
          console.log(`Error getting text for ${fieldName}: ${error}`);
          return '';
        }
      };

      // Improved getObjectContent function to better handle complex data structures
      const getObjectContent = async (
        locator: Locator,
        fieldName: string
      ): Promise<{}> => {
        try {
          const object: Record<string, any> = {};
          const definitionList = locator.locator('dl');
          const termsLocators = await definitionList.locator('dt').all();

          for (const termLocator of termsLocators) {
            const term = await termLocator.textContent();
            if (!term) {
              console.log(`No term found for ${fieldName} in object`);
              continue;
            }

            const termText = term.trim();
            // Find the definition detail that corresponds to this term
            const ddLocator = termLocator.locator('xpath=./following-sibling::dd[1]');
            const value = await ddLocator.textContent() || '';
            object[termText] = value.trim();
          }

          return object;
        } catch (error) {
          console.log(`Error getting object content for ${fieldName}:`, error);
          return {};
        }
      };

      // Improved getObjectsContent function to handle arrays of objects properly
      const getObjectsContent = async (
        cellLocator: Locator,
        fieldName: string
      ): Promise<{}[]> => {
        try {
          const objects = [];
          const objectLocators = await cellLocator.locator('.panel').all();
          for (const objectLocator of objectLocators) {
            const object = await getObjectContent(objectLocator, `${fieldName} item`);
            if (Object.keys(object).length > 0) {
              objects.push(object);
            }
          }

          return objects;
        } catch (error) {
          console.log(`Error getting objects content for ${fieldName}:`, error);
          return [];
        }
      };

      // Helper function to safely parse dates
      const parseDate = (dateString: string): Date | undefined => {
        if (!dateString) return undefined;
        try {
          // Date strings will look like e.g. "2023-01-01 00:00 EET"
          // need to parse them so that zoned time is finally displayed correctly
          if (dateString.includes(" EET") || dateString.includes(" EEST")) {
            const dateWithoutTz = dateString.replace(/ (EET|EEST)$/, "");
            const tzDate = new TZDate(dateWithoutTz, "Europe/Helsinki");
            const date = new Date(tzDate.getTime());
            return isNaN(date.getTime()) ? undefined : date;
          } else {
            const date = new Date(dateString);
            return isNaN(date.getTime()) ? undefined : date;
          }
        } catch (error) {
          console.log(`Error parsing date: ${dateString}`, error);
          return undefined;
        }
      };

      // Get field values with safe extraction
      const visibilityValue = await this.getVisibility();
      const titleValue = await getTextContent(this.title, 'title');
      const frequencyValue = labelToFrequency(await getTextContent(this.frequency, 'frequency'));
      const dataContentCategoryValue = await readMobilityThemes(this.dataContentCategory, TOP_MOBILITY_THEMES);

      const descriptionValue = await getTextContent(this.description, 'description');

      const dataContentSubCategories = await readMobilityThemes(this.dataContentSubCategory, SUB_MOBILITY_THEMES);
      const dataContentSubCategoryValue = dataContentSubCategories.length > 0 ? dataContentSubCategories : undefined;
      const themeText = (await getTextContent(this.theme, 'theme')) ?? '';
      const themeValue = (Object.entries(themeLabels) as [Theme, string][])
        .map(([theme, label]) => ({ theme, position: themeText.indexOf(label) }))
        .filter(({ position }) => position >= 0)
        .sort((a, b) => a.position - b.position)
        .map(({ theme }) => theme);

      // Improved date parsing with validation
      const startTimestampText = await getTextContent(this.startTimestamp, 'startTimestamp');
      const endTimestampText = await getTextContent(this.endTimestamp, 'endTimestamp');

      const startTimestampValue = parseDate(startTimestampText);
      const endTimestampValue = parseDate(endTimestampText);

      const versionValue = await getTextContent(this.version, 'version');
      const versionNotesValue = await getTextContent(this.versionNotes, 'versionNotes');
      const languageText = (await getTextContent(this.language, 'language')) ?? '';
      const languageValue = (Object.entries(languageLabels) as [Language, string][])
        .map(([language, label]) => ({ language, position: languageText.indexOf(label) }))
        .filter(({ position }) => position >= 0)
        .sort((a, b) => a.position - b.position)
        .map(({ language }) => language);
      // The displayed labels are not separated, so look for each known label in the text and keep the displayed order
      const georeferencingMethodText = (await getTextContent(this.georeferencingMethod, 'georeferencingMethod')) ?? '';
      const georeferencingMethodValue = (Object.entries(georeferencingMethodLabels) as [GeoreferencingMethod, string][])
        .map(([method, label]) => ({ method, position: georeferencingMethodText.indexOf(label) }))
        .filter(({ position }) => position >= 0)
        .sort((a, b) => a.position - b.position)
        .map(({ method }) => method);
      const networkCoverageText = (await getTextContent(this.networkCoverage, 'networkCoverage')) ?? '';
      const networkCoverageValue = (Object.entries(networkCoverageLabels) as [NetworkCoverage, string][])
        .map(([coverage, label]) => ({ coverage, position: networkCoverageText.indexOf(label) }))
        .filter(({ position }) => position >= 0)
        .sort((a, b) => a.position - b.position)
        .map(({ coverage }) => coverage);
      let intendedInformationServiceText = (await getTextContent(this.intendedInformationService, 'intendedInformationService')) ?? '';
      // Match longest labels first and blank them out, so a label that is a substring of a longer one is not matched twice
      const intendedInformationServiceValue = (Object.entries(intendedInformationServiceLabels) as [IntendedInformationService, string][])
        .sort(([, a], [, b]) => b.length - a.length)
        .flatMap(([service, label]) => {
          const position = intendedInformationServiceText.indexOf(label);
          if (position < 0) {
            return [];
          }
          intendedInformationServiceText = intendedInformationServiceText.replace(label, ' '.repeat(label.length));
          return [{ service, position }];
        })
        .sort((a, b) => a.position - b.position)
        .map(({ service }) => service);
      // Each URL is a separate link; read the hrefs, as a URL can itself contain another URL
      const urlToQualityDescriptionValue = await this.urlToQualityDescription
        .locator('a')
        .evaluateAll((links) => links.map((link) => link.getAttribute('href') ?? ''));
      const spatialReferenceSystemText = (await getTextContent(this.spatialReferenceSystem, 'spatialReferenceSystem')) ?? '';
      const intSpatialReferenceSystemValue = [...spatialReferenceSystemText.matchAll(/EPSG:(\d+)/g)]
        .map((match) => parseInt(match[1]!));

      // Extract values for optional fields
      const optionalValues: OptionalDatasetInfoValues = {
        'dataContentSubCategory': dataContentSubCategoryValue,
        'theme': themeValue,
        'version': versionValue,
        'versionNotes': versionNotesValue,
        'language': languageValue,
        'georeferencingMethod': georeferencingMethodValue,
        'networkCoverage': networkCoverageValue,
        'intendedInformationService': intendedInformationServiceValue,
        'urlToQualityDescription': urlToQualityDescriptionValue,
        'spatialReferenceSystem': intSpatialReferenceSystemValue,
        'ianaTimezone': 'Europe/Helsinki'
      };

      // Only add date fields if they're valid
      if (startTimestampValue) {
        optionalValues.startTimestamp = startTimestampValue;
      }

      if (endTimestampValue) {
        optionalValues.endTimestamp = endTimestampValue;
      }

      const relatedText = await getTextContent(this.relatedDatasets, 'relatedDatasets');
      if (relatedText) {
        const relatedLinksAsString = relatedText.split(/[\s]+/).map(item => item.trim());
        optionalValues.relatedDatasets = relatedLinksAsString
      } else {
        optionalValues.relatedDatasets = [];
      }
      const isReferencedByText = await getTextContent(this.isReferencedBy, 'isReferencedBy');
      if (isReferencedByText) {
        const isReferencedBylinksAsString = isReferencedByText.split(/[\s]+/).map(item => item.trim());
        optionalValues.isReferencedBy = isReferencedBylinksAsString
      } else {
        optionalValues.isReferencedBy = [];
      }

      const transportModeValues = await getTextContent(this.transportMode, 'transportMode');
      if (transportModeValues) {
        const modesAsString = transportModeValues.split(/(?=[A-Z])/).map(item => item.trim()).map(string => labelToTransportMode(string));
        optionalValues.transportMode = modesAsString
      } else {
        optionalValues.transportMode = [];
      }

      const regionalCoverageLabels = await getTextContent(this.regionalCoverage, 'regionalCoverage');
      const regionalCoverageValues = new Set<RegionalCoverage>();
      if (regionalCoverageLabels) {
        const values = regionalCoverageLabels.split(/(?=[A-Z])/).map(item => item.trim()).map(string => labelToRegionalCoverage(string));
        values.forEach(value => regionalCoverageValues.add(value));
      }

      const finnishObjectToContactPoint = (finnishContactPoint: Record<string, any>): ContactPoint => {
        const telephone = finnishContactPoint["Puhelinnumero"]
        const contactPoint = {
          countryName: finnishContactPoint["Maa"],
          email: finnishContactPoint["Sähköposti"],
          fullName: finnishContactPoint["Koko nimi"],
          locality: finnishContactPoint["Kaupunki"],
          postalCode: finnishContactPoint["Postinumero"],
          region: finnishContactPoint["Alue"],
          streetAddress: finnishContactPoint["Katuosoite"],
          telephone: telephone ? telephone.replace(/ /g, '') : undefined,
          type: (finnishContactPoint["Yhteystiedon tyyppi"] === "Henkilö" ? PERSON_CONTACT : ORGANIZATION_CONTACT),
          affiliation: finnishContactPoint["Taustaorganisaatio"],
          url: finnishContactPoint["Verkkosivu"],
        }
        // The page shows only the fields a contact has; leave the others out as the test data does.
        return Object.fromEntries(Object.entries(contactPoint).filter(([, value]) => value !== undefined)) as ContactPoint
      }

      const finnishObjectToAssessment = (finnishAssessment: Record<string, any>): Assessment => {
        return {
          date: parseDate(finnishAssessment["Arvion päivämäärä"]),
          urlToResult: finnishAssessment["Arvion tulos"]
        }
      }

      const finnishObjectToRightsHolder = (finnishRightsHolder: Record<string, any>): RightsHolder => {
        return {
          organization: finnishRightsHolder["Organisaatio"],
        }
      }

      // Get contact points with improved typing
      optionalValues.contactPoints = await getObjectsContent(
        this.contactPoints,
        'contactPoints'
      ).then(contactPoints => contactPoints.map(finnishObjectToContactPoint));

      // Get assessment with improved typing (single assessment, not array)
      const assessmentData = await getObjectsContent(
        this.assessment,
        'assessment'
      );
      if (assessmentData && assessmentData.length > 0) {
        optionalValues.assessment = finnishObjectToAssessment(assessmentData[0]);
      }

      // Get rights holders with improved typing
      optionalValues.rightsHolders = await getObjectsContent(
        this.rightsHolders,
        'rightsHolders'
      ).then(rightsHolders => rightsHolders.map(finnishObjectToRightsHolder));

      const datasetInfo = new DatasetInfo(
        visibilityValue,
        titleValue,
        frequencyValue,
        regionalCoverageValues,
        dataContentCategoryValue,
        descriptionValue,
        this.datasetId,
        optionalValues
      );
      console.log('DatasetInfo found from the page:', datasetInfo);
      return datasetInfo
    } catch (error) {
      console.error("Error in getDatasetInfo:", error);
      throw error;
    }
  }

  async getVisibility(): Promise<Visibility> {
    const isBadgeVisible = await isVisible(this.visibilityBadge);
    if (isBadgeVisible) {
      return 'private';
    } else {
      return 'public';
    }
  }
}

setPom(URL.Dataset, DatasetPage);
