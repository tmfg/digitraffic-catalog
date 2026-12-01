import { getKnownUserOrThrow, test } from '../fixtures/users';
import { DatasetInfo } from "../models/dataset-info";
import { ResourceInfo } from "../models/resource-info";
import { DatasetPage, NewResourcePage } from "../page-object-models";
import { OrganizationEditorView } from "../user-views/organization-editor-view";

export { getKnownUserOrThrow };

/**
 * Create a dataset through the dataset form as an organisation editor.
 *
 * With `resourceInfo` the first resource is added too, which publishes the dataset. Without it
 * CKAN keeps the dataset as a draft, which only the organisation's members can open: use a
 * resource when the test needs an anonymous reader.
 */
export async function createDataset(
  organizationEditor: any,
  datasetInfo: DatasetInfo,
  resourceInfo?: ResourceInfo
) {
  const organizationView = await OrganizationEditorView.of(organizationEditor);
  const resourceView = await organizationView
    .browseToNewDatasetPage()
    .then(view => view.fillNewDatasetInfo(datasetInfo))
    .then(view => view.saveDataset());
  await test.expect(resourceView.getPOM()).toBeInstanceOf(NewResourcePage);
  const datasetId = resourceView.getPOM<NewResourcePage>().datasetId;
  if (!datasetId) throw new Error("Dataset ID is undefined");

  if (!resourceInfo) {
    return {
      datasetId,
      datasetUrl: new URL(`/dataset/${datasetId}`, resourceView.getPage().url()).toString(),
      datasetView: resourceView,
      datasetInfo
    };
  }

  const datasetView = await resourceView
    .fillNewResourceInfo(resourceInfo.cloneWith({ datasetId }))
    .then(view => view.saveResource());
  const datasetUrl = datasetView.getPage().url();
  await test.expect(datasetView.getPOM()).toBeInstanceOf(DatasetPage);
  await test.expect(datasetUrl).toMatch(/\/dataset\/[0-9a-fA-F-]+$/);
  return {
    datasetId,
    datasetUrl,
    datasetView,
    datasetInfo
  };
}
