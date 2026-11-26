import { initialize } from "../module-constructs/module";

/**
 * The contact-point picker of the dataset form (T25). The server renders one optgroup per
 * organisation the user may publish in; this module offers only the optgroup of the organisation
 * selected in owner_org, clears a choice that no longer fits when owner_org changes, and tells
 * when that organisation has no contacts (with a link to its Contacts page for its admins).
 * The link opens in a new tab; when the user returns, the contacts are reloaded so that a contact
 * added there can be picked without losing the form.
 */
type ContactDict = { id: string; fn: string; has_email: string };

type OrganizationContactSelectMO = {
  _groups: HTMLOptGroupElement[];
  _blank: HTMLOptionElement | null;
  _ownerSelect: () => JQuery<HTMLSelectElement>;
  _showContactsOf: (organizationId: string) => void;
  _showNoContactsNotice: (group: HTMLOptGroupElement | undefined) => void;
  _reloadContacts: () => Promise<void>;
};

const OrganizationContactSelect: ckan.Module<HTMLSelectElement, OrganizationContactSelectMO> = {
  _groups: [],
  _blank: null,
  initialize() {
    initialize.apply(this);
    const select = this.el[0];
    // The copy in scheming's repeating-panel template: scheming has already taken its HTML and
    // removed it from the page, so it is never shown.
    if (!document.body.contains(select)) {
      return;
    }
    this._blank = select.querySelector<HTMLOptionElement>('option[value=""]');
    this._groups = Array.from(select.querySelectorAll<HTMLOptGroupElement>("optgroup"));
    const owner = this._ownerSelect();
    if (owner.length === 0) {
      return;
    }
    this._showContactsOf(String(owner.val() ?? ""));
    owner.on("change", () => this._showContactsOf(String(owner.val() ?? "")));
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") {
        void this._reloadContacts();
      }
    });
  },
  _ownerSelect(): JQuery<HTMLSelectElement> {
    return $<HTMLSelectElement>('select[name="owner_org"]');
  },
  _showContactsOf(organizationId: string): void {
    const select = this.el[0];
    const chosen = select.value;
    const group = this._groups.find((candidate) => candidate.dataset["organizationId"] === organizationId);
    select.replaceChildren(...(this._blank ? [this._blank] : []), ...(group ? [group] : []));
    const stillOffered = group !== undefined && Array.from(group.querySelectorAll("option")).some((option) => option.value === chosen);
    select.value = stillOffered ? chosen : "";
    this._showNoContactsNotice(group);
  },
  _showNoContactsNotice(group: HTMLOptGroupElement | undefined): void {
    const formGroup = this.el.closest(".form-group");
    const notice = formGroup.find("[data-organization-contact-none]");
    const manage = notice.find<HTMLAnchorElement>("[data-organization-contact-manage]");
    const hasContacts = group !== undefined && group.querySelector("option") !== null;
    notice.toggleClass("d-none", hasContacts || group === undefined);
    const contactsUrl = group?.dataset["contactsUrl"];
    manage.toggleClass("d-none", !contactsUrl);
    if (contactsUrl) {
      manage.attr("href", contactsUrl);
    }
  },
  async _reloadContacts(): Promise<void> {
    const select = this.el[0];
    const api = select.dataset["contactsApi"];
    const organizationId = String(this._ownerSelect().val() ?? "");
    const group = this._groups.find((candidate) => candidate.dataset["organizationId"] === organizationId);
    if (!api || !group || !document.body.contains(select)) {
      return;
    }
    try {
      const response = await fetch(`${api}?organization_id=${encodeURIComponent(organizationId)}`, {
        credentials: "same-origin",
      });
      if (!response.ok) {
        return;
      }
      const body = (await response.json()) as { success: boolean; result: ContactDict[] };
      if (!body.success) {
        return;
      }
      const chosen = select.value;
      group.replaceChildren(...body.result.map((contact) => new Option(`${contact.fn} <${contact.has_email}>`, contact.id)));
      select.value = chosen;
      this._showContactsOf(organizationId);
    } catch {
      // The server-rendered contacts stay in place.
    }
  },
};

ckan.module("organization-contact-select", OrganizationContactSelect);
