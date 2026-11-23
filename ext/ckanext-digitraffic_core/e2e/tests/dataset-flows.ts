import { getKnownUserOrThrow, test } from '../fixtures/users';
import { DatasetInfo } from "../models/dataset-info";
import { ResourceInfo } from "../models/resource-info";
import { DatasetPage, NewResourcePage } from "../page-object-models";
import { OrganizationEditorView } from "../user-views/organization-editor-view";

export { getKnownUserOrThrow };

/**
 * Create a dataset (and optionally its first resource) through the dataset form as an organisation editor.
 */
export async function createDataset(
  organizationEditor: any,
  datasetInfo: DatasetInfo,
  resourceInfo?: ResourceInfo
) {
  const organizationView = await OrganizationEditorView.of(organizationEditor);
  let datasetId = "";
  let datasetUrl = "";
  let datasetView;

  await organizationView
    .browseToNewDatasetPage()
    .then(view => datasetView = view)
    .then(view => view.fillNewDatasetInfo(datasetInfo))
    .then(view => view.saveDataset())
    .then(async resourceView => {
      await test.expect(resourceView.getPOM()).toBeInstanceOf(NewResourcePage);
      const id = resourceView.getPOM<NewResourcePage>().datasetId;
      if (!id) throw new Error("Dataset ID is undefined");
      datasetId = id;
      if (resourceInfo) {
        const resourceInfoWithDatasetId = resourceInfo.cloneWith({
          datasetId: datasetId
        });
        return resourceView.fillNewResourceInfo(resourceInfoWithDatasetId)
          .then(view => view.saveResource());
      } else {
        return resourceView;
      }
    })
    .then(async view => {
      datasetView = view;
      datasetUrl = view.getPage().url();
      await test.expect(view.getPOM()).toBeInstanceOf(DatasetPage);
      await test.expect(datasetUrl).toMatch(/\/dataset\/[0-9a-fA-F-]+$/);
    });

  return {
    datasetId,
    datasetUrl,
    datasetView,
    datasetInfo
  };
}
