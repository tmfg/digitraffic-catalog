import { initialize } from "../module-constructs/module";

/**
 * The dataset form's contact picker. The server renders the contacts of one organisation; this
 * module loads those of the organisation chosen in owner_org, and reloads them when the user
 * returns from the Contacts page, which the no-contacts notice opens in a new tab.
 */
type ContactDict = { id: string; fn: string; has_email: string; affiliation_title?: string };

// The same label as OrganizationContact.as_choice_label on the server.
const choiceLabel = (contact: ContactDict): string =>
  contact.affiliation_title
    ? `${contact.fn}, ${contact.affiliation_title} <${contact.has_email}>`
    : `${contact.fn} <${contact.has_email}>`;

type OrganizationContactSelectMO = {
  _organizationId: string;
  _contactsUrls: Record<string, string>;
  _loads: number;
  _ownerSelect: () => JQuery<HTMLSelectElement>;
  _loadContactsOf: (organizationId: string) => Promise<void>;
  _showContacts: (contacts: ContactDict[]) => void;
  _showNoContactsNotice: () => void;
};

const OrganizationContactSelect: ckan.Module<HTMLSelectElement, OrganizationContactSelectMO> = {
  _organizationId: "",
  _contactsUrls: {},
  _loads: 0,
  initialize() {
    initialize.apply(this);
    const select = this.el[0];
    // The copy in scheming's repeating-panel template, already taken out of the page.
    if (!document.body.contains(select)) {
      return;
    }
    this._organizationId = select.dataset["organizationId"] ?? "";
    this._contactsUrls = JSON.parse(select.dataset["contactsUrls"] ?? "{}") as Record<string, string>;
    const owner = this._ownerSelect();
    if (owner.length === 0) {
      return;
    }
    // Scheming clones added panels from markup kept since page load, so their contacts may be stale.
    void this._loadContactsOf(String(owner.val() ?? ""));
    owner.on("change", () => void this._loadContactsOf(String(owner.val() ?? "")));
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") {
        void this._loadContactsOf(this._organizationId);
      }
    });
  },
  _ownerSelect(): JQuery<HTMLSelectElement> {
    return $<HTMLSelectElement>('select[name="owner_org"]');
  },
  async _loadContactsOf(organizationId: string): Promise<void> {
    const select = this.el[0];
    const api = select.dataset["contactsApi"];
    const load = ++this._loads;
    if (organizationId !== this._organizationId) {
      const blank = select.querySelector<HTMLOptionElement>('option[value=""]');
      select.replaceChildren(...(blank ? [blank] : []));
      this._organizationId = organizationId;
      this.el.closest(".form-group").find("[data-organization-contact-none]").addClass("d-none");
    }
    if (!api || !organizationId || !document.body.contains(select)) {
      return;
    }
    try {
      const response = await fetch(`${api}?organization_id=${encodeURIComponent(organizationId)}`, {
        credentials: "same-origin",
      });
      const body = response.ok ? ((await response.json()) as { success: boolean; result: ContactDict[] }) : null;
      if (body?.success && load === this._loads) {
        this._showContacts(body.result);
      }
    } catch {
      // The contacts already shown stay in place.
    }
  },
  _showContacts(contacts: ContactDict[]): void {
    const select = this.el[0];
    const chosen = select.value;
    const blank = select.querySelector<HTMLOptionElement>('option[value=""]');
    select.replaceChildren(
      ...(blank ? [blank] : []),
      ...contacts.map((contact) => new Option(choiceLabel(contact), contact.id)),
    );
    select.value = contacts.some((contact) => contact.id === chosen) ? chosen : "";
    this._showNoContactsNotice();
  },
  _showNoContactsNotice(): void {
    const notice = this.el.closest(".form-group").find("[data-organization-contact-none]");
    const manage = notice.find<HTMLAnchorElement>("[data-organization-contact-manage]");
    const hasContacts = this.el[0].querySelector('option:not([value=""])') !== null;
    notice.toggleClass("d-none", hasContacts || !this._organizationId);
    const contactsUrl = this._contactsUrls[this._organizationId];
    manage.toggleClass("d-none", !contactsUrl);
    manage.attr("href", contactsUrl ?? "#");
  },
};

ckan.module("organization-contact-select", OrganizationContactSelect);
