import {
    ChevronDown,
    ChevronUp,
    createIcons,
    ExternalLink,
    Globe,
    Mail,
    Menu,
    User,
} from "lucide";
import "./modules/app-navigation";
import "./modules/dataset-form";
import "./modules/form-layout";
import "./modules/image-upload";
import "./modules/iri-fragment-input";
import "./modules/language-menu";
import "./modules/language-toggle-buttons";
import "./modules/multi-select";
import "./modules/nav-dropdown";
import "./modules/organization-contact-form";
import "./modules/organization-contact-select";
import "./modules/temporal-coverage";
import "./modules/top-navigation";
import "./modules/user-actions";
import "./popover-listener";

jQuery(function () {
  $(".js-disabled").removeClass("js-disabled");
  createIcons({
    icons: {
      ExternalLink,
      User,
      Menu,
      Globe,
      ChevronDown,
      ChevronUp,
      Mail,
    },
  });
});
