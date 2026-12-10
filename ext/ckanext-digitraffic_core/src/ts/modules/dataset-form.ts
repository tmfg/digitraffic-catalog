import { initialize } from "../module-constructs/module";
import { type FdsDropdown, type FdsDropdownOption } from "@fintraffic/fds-coreui-components/dist/dropdown";
import { MOBILITY_THEME_TREE, isTopMobilityTheme } from "../model/mobility-theme";

type ThemeOption = FdsDropdownOption<string>

// The multi-select fields start as <select> elements and are replaced by fds-dropdowns once the web component is defined
type ThemeField = HTMLSelectElement | FdsDropdown<string>

type DatasetFormWrapperMO = {
  _subcategoryOptions: ThemeOption[],
  _getCategoryField: () => ThemeField | undefined,
  _getSubcategoryField: () => ThemeField | undefined,
  _selectedValues: (field: ThemeField | undefined) => string[],
  _onCategoriesChanged: () => void,
  _showSubcategoriesOf: (categories: string[]) => void,
}

const DatasetFormWrapper: ckan.Module<HTMLElement, DatasetFormWrapperMO> = {
  _subcategoryOptions: [],
  initialize(this) {
    initialize.apply(this);
    // The server renders every subcategory with its label in the page language; keep them to choose from later
    const subcategoryField = this._getSubcategoryField()
    this._subcategoryOptions = subcategoryField instanceof HTMLSelectElement
      ? Array.from(subcategoryField.options)
        .filter(option => option.value)
        .map(option => ({ label: option.text.trim(), value: option.value }))
      : [...(subcategoryField?.options ?? [])]

    // fds-dropdown dispatches "select", the <select> it replaces dispatches "change"
    this.el.on("select change", "#field-mobility_theme", this._onCategoriesChanged)
    this._showSubcategoriesOf(this._selectedValues(this._getCategoryField()))
  },
  _getCategoryField(): ThemeField | undefined {
    return this.$<ThemeField>("#field-mobility_theme")[0]
  },
  _getSubcategoryField(): ThemeField | undefined {
    return this.$<ThemeField>("#field-mobility_theme_sub")[0]
  },
  _selectedValues(field: ThemeField | undefined): string[] {
    if (field instanceof HTMLSelectElement) {
      return Array.from(field.selectedOptions).map(option => option.value).filter(value => value)
    }
    const value = field?.value
    if (Array.isArray(value)) {
      return value.map(option => option.value)
    }
    return value ? [value.value] : []
  },
  _onCategoriesChanged() {
    this._showSubcategoriesOf(this._selectedValues(this._getCategoryField()))
  },
  _showSubcategoriesOf(categories: string[]) {
    const subcategoriesOfCategories = new Set<string>(
      categories.filter(isTopMobilityTheme).flatMap(category => MOBILITY_THEME_TREE[category])
    )
    const options = this._subcategoryOptions.filter(option => subcategoriesOfCategories.has(option.value))
    const field = this._getSubcategoryField()
    if (!field) {
      return
    }
    // A subcategory stays chosen only while one of its categories is chosen
    const selected = new Set(this._selectedValues(field).filter(value => subcategoriesOfCategories.has(value)))

    if (field instanceof HTMLSelectElement) {
      // The multi-select module reads the selected attribute, so set it as the option's default
      field.replaceChildren(...options.map(option =>
        new Option(option.label, option.value, selected.has(option.value), selected.has(option.value))))
    } else {
      field.options = options
      const selectedOptions = options.filter(option => selected.has(option.value))
      field.value = selectedOptions.length > 0 ? selectedOptions : undefined
      // fds-dropdown updates the submitted values only when the user picks an option, so update them here
      field.updateComplete.then(() =>
        (field as unknown as { setFormValue: () => void }).setFormValue())
    }
    $(field).closest(".form-group").toggle(options.length > 0)
  },
}

ckan.module('digitraffic_core_dataset_form_wrapper', DatasetFormWrapper)
