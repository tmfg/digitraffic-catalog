import {Dropdown, type DropdownMO} from "../module-constructs/dropdown";

const NavDropdown: ckan.Module<HTMLLIElement, DropdownMO> = {
  ...Dropdown<HTMLLIElement>(),
  _getMenuController(): JQuery<HTMLButtonElement> {
    return this.el.find(".nav-dropdown-button")
  },

  _getMenu(): JQuery<HTMLUListElement> {
    return this.el.find(".nav-dropdown-menu")
  }
}

ckan.module('digitraffic_core_nav_dropdown', NavDropdown)
