import { initialize } from "../module-constructs/module";

/**
 * The organisation Contacts form: the affiliation and the privacy hint concern only a person, so
 * they are hidden while the contact type is an organisation. Without JavaScript they stay visible.
 */
const INDIVIDUAL = "http://www.w3.org/2006/vcard/ns#Individual";

type OrganizationContactFormMO = {
  _kindSelect: () => JQuery<HTMLSelectElement>;
  _showPersonFields: () => void;
};

const OrganizationContactForm: ckan.Module<HTMLFormElement, OrganizationContactFormMO> = {
  initialize() {
    initialize.apply(this);
    this._kindSelect().on("change", this._showPersonFields);
    this._showPersonFields();
  },
  _kindSelect(): JQuery<HTMLSelectElement> {
    return this.el.find<HTMLSelectElement>('select[name="contact_point_type"]');
  },
  _showPersonFields(): void {
    const isPerson = this._kindSelect().val() === INDIVIDUAL;
    this.el.find("[data-person-only]").toggleClass("d-none", !isPerson);
  },
};

ckan.module("organization-contact-form", OrganizationContactForm);
