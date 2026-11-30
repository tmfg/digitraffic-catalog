!function(t){"use strict";function e(t){var e=Object.create(null);return t&&Object.keys(t).forEach(function(i){if("default"!==i){var a=Object.getOwnPropertyDescriptor(t,i);Object.defineProperty(e,i,a.get?a:{enumerable:!0,get:function(){return t[i]}})}}),e.default=t,Object.freeze(e)}var i=e(t);
/**
   * @license lucide v1.14.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */const a={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"},o=([t,e,i])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",t);return Object.keys(e).forEach(t=>{a.setAttribute(t,String(e[t]))}),i?.length&&i.forEach(t=>{const e=o(t);a.appendChild(e)}),a},s=t=>"string"==typeof t?t:t&&t.class?t.class&&"string"==typeof t.class?t.class.split(" "):t.class&&Array.isArray(t.class)?t.class:"":"",n=(t,{nameAttr:e,icons:i,attrs:n})=>{const r=t.getAttribute(e);if(null==r)return;const l=i[(t=>{const e=(t=>t.replace(/^([A-Z])|[\s-_]+(\w)/g,(t,e,i)=>i?i.toUpperCase():e.toLowerCase()))(t);return e.charAt(0).toUpperCase()+e.slice(1)})(r)];if(!l)return console.warn(`${t.outerHTML} icon name was not found in the provided icons object.`);const d=(t=>Array.from(t.attributes).reduce((t,e)=>(t[e.name]=e.value,t),{}))(t),h=(t=>{for(const e in t)if(e.startsWith("aria-")||"role"===e||"title"===e)return!0;return!1})(d)?{}:{"aria-hidden":"true"},p={...a,"data-lucide":r,...h,...n,...d},c=((...t)=>t.filter((t,e,i)=>Boolean(t)&&""!==t.trim()&&i.indexOf(t)===e).join(" ").trim())("lucide",`lucide-${r}`,...s(d),...s(n));c&&Object.assign(p,{class:c});const m=((t,e={})=>{const i={...a,...e};return o(["svg",i,t])})(l,p);return t.parentNode?.replaceChild(m,t)},r=[["path",{d:"m6 9 6 6 6-6"}]],l=[["path",{d:"m18 15-6-6-6 6"}]],d=[["path",{d:"M15 3h6v6"}],["path",{d:"M10 14 21 3"}],["path",{d:"M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"}]],h=[["circle",{cx:"12",cy:"12",r:"10"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"}],["path",{d:"M2 12h20"}]],p=[["path",{d:"M4 5h16"}],["path",{d:"M4 12h16"}],["path",{d:"M4 19h16"}]],c=[["path",{d:"M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"}],["circle",{cx:"12",cy:"7",r:"4"}]],m=({icons:t={},nameAttr:e="data-lucide",attrs:i={},root:a=document,inTemplates:o}={})=>{if(!Object.values(t).length)throw new Error("Please provide an icons object.\nIf you want to use all the icons you can import it like:\n `import { createIcons, icons } from 'lucide';\nlucide.createIcons({icons});`");if(void 0===a)throw new Error("`createIcons()` only works in a browser environment.");if(Array.from(a.querySelectorAll(`[${e}]`)).forEach(a=>n(a,{nameAttr:e,icons:t,attrs:i})),o){Array.from(a.querySelectorAll("template")).forEach(a=>m({icons:t,nameAttr:e,attrs:i,root:a.content,inTemplates:o}))}if("data-lucide"===e){const e=a.querySelectorAll("[icon-name]");e.length>0&&(console.warn("[Lucide] Some icons were found with the now deprecated icon-name attribute. These will still be replaced for backwards compatibility, but will no longer be supported in v1.0 and you should switch to data-lucide"),Array.from(e).forEach(e=>n(e,{nameAttr:"icon-name",icons:t,attrs:i})))}};
/**
   * @license lucide v1.14.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */function g(){$.proxyAll(this,/^_/)}const y=()=>({initialize(){g.apply(this),this._getMenuController().on("click",this._onMenuControllerClick),this._getMenuController().on("keydown",this._onMenuControllerKeyDown),this._getMenu().on("keydown",this._onMenuKeyDown)},_onMenuControllerClick(t){this._getMenuController().has(t.target)&&this._toggleList()},_onMenuControllerKeyDown(t){if(this._getMenuController().has(t.target)){const{key:e}=t;switch(e){case" ":case"Enter":t.preventDefault(),this._toggleList();break;case"ArrowDown":t.preventDefault(),this._focus("first")}}},_onMenuKeyDown(t){if(this._getMenuController().is(":visible")&&this._getMenu().has(t.target)){const{key:e}=t;switch(e){case"Escape":t.preventDefault(),this._closeList(),this._focus("menuController");break;case"ArrowDown":$(t.target).is("select")||(t.preventDefault(),this._focus("next"));break;case"ArrowUp":$(t.target).is("select")||(t.preventDefault(),this._focus("previous"))}}},_expandedClass:"expanded",_focus(t){let e;const i=this.el.find(":focus")[0],a=!!i&&!!this._getMenu().has(i),o=a&&this._getMenu().find("a:last")[0]===i,s=a&&this._getMenu().find("a:first")[0]===i;switch(t){case"first":e=this._getMenu().find("a:first");break;case"menuController":e=this._getMenuController();break;case"next":if(a){if(o)return;{const t=this._getMenu().find("a");e=t.filter(e=>e>0&&t[e-1]===i)}}else e=this._getMenu().find("a:first");break;case"previous":if(a){if(s)return;{const t=this._getMenu().find("a");e=t.filter(e=>e<t.length-1&&t[e+1]===i)}}else e=this._getMenu().find("a:first")}e.trigger("focus")},_toggleList(){this._isMenuOpen()?(this._closeList(),this._focus("menuController")):(this._openList(),this._focus("first"))},_isMenuOpen(){return this._getMenu().hasClass(this._expandedClass)},_closeList(){const t=this._getMenuController();this._getMenu().removeClass(this._expandedClass),t.attr("aria-expanded","false")},_openList(){const t=this._getMenuController();this._getMenu().addClass(this._expandedClass),t.attr("aria-expanded","true")},_getMenuController(){throw Error("No controller")},_getMenu(){throw Error("No menu")}}),u={...y(),_getMenuController:()=>$("#app-nav-hamburger-button"),_getMenu:()=>$("#nav-interactions-wrapper")};ckan.module("digitraffic_core_app_navigation",u);const f={"https://w3id.org/mobilitydcat-ap/mobility-theme/air-and-space-travel":[],"https://w3id.org/mobilitydcat-ap/mobility-theme/cycle-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/network-closures-diversions","https://w3id.org/mobilitydcat-ap/mobility-theme/network-detailed-attributes","https://w3id.org/mobilitydcat-ap/mobility-theme/network-geometry-and-lane-character"],"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-traffic-signs-and-regulations":["https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/direction-of-travel-on-reversible-lanes","https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-overtaking-bans-on-heavy-goods-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-speed-limits","https://w3id.org/mobilitydcat-ap/mobility-theme/lane-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/other-access-restrictions-and-traffic-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/other-temporary-traffic-management-measures-or-plans","https://w3id.org/mobilitydcat-ap/mobility-theme/road-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-closures-and-access-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/filling-and-charging-stations":["https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-charging-points-for-electric-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-filling-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-charging-points","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-filling-stations"],"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-and-logistics":["https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-delivery-areas","https://w3id.org/mobilitydcat-ap/mobility-theme/freight-delivery-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-delivery-areas"],"https://w3id.org/mobilitydcat-ap/mobility-theme/general-information-for-trip-planning-":["https://w3id.org/mobilitydcat-ap/mobility-theme/address-identifiers","https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-costs","https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-environmental-factors","https://w3id.org/mobilitydcat-ap/mobility-theme/points-of-interest","https://w3id.org/mobilitydcat-ap/mobility-theme/topographic-places"],"https://w3id.org/mobilitydcat-ap/mobility-theme/other":[],"https://w3id.org/mobilitydcat-ap/mobility-theme/parking-service-and-rest-area-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/bike-parking-locations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-locations-and-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/park-and-ride-stops","https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-locations-and-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-locations-and-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-accessibility-facilities","https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-geometry"],"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-non-scheduled-transport":["https://w3id.org/mobilitydcat-ap/mobility-theme/accesibility-information-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/fares","https://w3id.org/mobilitydcat-ap/mobility-theme/locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/provider-data","https://w3id.org/mobilitydcat-ap/mobility-theme/reservation-and-purchase-options","https://w3id.org/mobilitydcat-ap/mobility-theme/service-areas-and-service-times"],"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-scheduled-transport":["https://w3id.org/mobilitydcat-ap/mobility-theme/basic-commercial-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/basic-common-standard-fares","https://w3id.org/mobilitydcat-ap/mobility-theme/common-fare-products","https://w3id.org/mobilitydcat-ap/mobility-theme/connection-links","https://w3id.org/mobilitydcat-ap/mobility-theme/disruptions-delays-cancellations","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/hours-of-operation","https://w3id.org/mobilitydcat-ap/mobility-theme/network-topology-and-routes-lines","https://w3id.org/mobilitydcat-ap/mobility-theme/operational-calendar","https://w3id.org/mobilitydcat-ap/mobility-theme/passenger-classes","https://w3id.org/mobilitydcat-ap/mobility-theme/planned-interchanges-between-scheduled-services","https://w3id.org/mobilitydcat-ap/mobility-theme/purchase-information","https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-estimated-departure-and-arrival-times","https://w3id.org/mobilitydcat-ap/mobility-theme/special-fare-products","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-accessibility-and-paths-within-facility","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-geometry-and-map-layout","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-location-and-features","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-status-of-features","https://w3id.org/mobilitydcat-ap/mobility-theme/timetables-static","https://w3id.org/mobilitydcat-ap/mobility-theme/transport-operators","https://w3id.org/mobilitydcat-ap/mobility-theme/vehicle-details"],"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/current-travel-times","https://w3id.org/mobilitydcat-ap/mobility-theme/expected-delays","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-length-of-queues","https://w3id.org/mobilitydcat-ap/mobility-theme/predicted-travel-times","https://w3id.org/mobilitydcat-ap/mobility-theme/speed","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-data-at-border-crossings-to-third-countries","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-volume","https://w3id.org/mobilitydcat-ap/mobility-theme/waiting-time-at-border-crossings-to-non-eu-member-states"],"https://w3id.org/mobilitydcat-ap/mobility-theme/road-events-and-conditions":["https://w3id.org/mobilitydcat-ap/mobility-theme/accidents-and-incidents","https://w3id.org/mobilitydcat-ap/mobility-theme/poor-road-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/road-weather-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/road-work-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/long-term-road-works","https://w3id.org/mobilitydcat-ap/mobility-theme/short-term-road-works"],"https://w3id.org/mobilitydcat-ap/mobility-theme/sharing-and-hiring-services":["https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods"],"https://w3id.org/mobilitydcat-ap/mobility-theme/static-road-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/geometry","https://w3id.org/mobilitydcat-ap/mobility-theme/gradients","https://w3id.org/mobilitydcat-ap/mobility-theme/junctions","https://w3id.org/mobilitydcat-ap/mobility-theme/number-of-lanes","https://w3id.org/mobilitydcat-ap/mobility-theme/road-classification","https://w3id.org/mobilitydcat-ap/mobility-theme/road-width"],"https://w3id.org/mobilitydcat-ap/mobility-theme/static-traffic-signs-and-regulations":["https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/other-static-traffic-signs","https://w3id.org/mobilitydcat-ap/mobility-theme/other-traffic-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/permanent-access-restrictions","https://w3id.org/mobilitydcat-ap/mobility-theme/speed-limits","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-circulation-plans","https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-access-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/toll-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/applicable-road-user-charges-and-payment-methods","https://w3id.org/mobilitydcat-ap/mobility-theme/identification-of-tolled-roads","https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-tolling-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods-for-tolls"],"https://w3id.org/mobilitydcat-ap/mobility-theme/waterways-and-water-bodies":[]},b=new Set(Object.keys(f)),v=new Set(Object.values(f).flat()),_={"https://w3id.org/mobilitydcat-ap/mobility-theme/accesibility-information-for-vehicles":{en:"Accesibility information for vehicles",fi:"Ajoneuvojen esteettömyystiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/accidents-and-incidents":{en:"Accidents and incidents",fi:"Liikenneonnettomuudet ja -häiriöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/address-identifiers":{en:"Address identifiers",fi:"Osoitetunnisteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/air-and-space-travel":{en:"Air and space travel",fi:"Ilma- ja avaruusmatkailu"},"https://w3id.org/mobilitydcat-ap/mobility-theme/applicable-road-user-charges-and-payment-methods":{en:"Applicable road user charges and payment methods",fi:"Sovellettavat tienkäyttömaksut ja maksutavat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-charging-points-for-electric-vehicles":{en:"Availability of charging points for electric vehicles",fi:"Sähköajoneuvojen latauspisteiden saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-delivery-areas":{en:"Availability of delivery areas",fi:"Lastaus- ja purkauspaikkojen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-filling-stations":{en:"Availability of filling stations",fi:"Tankkausasemien saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/basic-commercial-conditions":{en:"Basic commercial conditions",fi:"Kaupalliset perusehdot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/basic-common-standard-fares":{en:"Basic common standard fares",fi:"Yleiset perusmaksut"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-availability":{en:"Bike-hiring Availability",fi:"Vuokrapyörien saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-stations":{en:"Bike-hiring Stations",fi:"Pyöränvuokrausasemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-parking-locations":{en:"Bike-parking locations",fi:"Polkupyöräparkit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-availability":{en:"Bike sharing Availability",fi:"Kaupunkipyörien saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-locations-and-stations":{en:"Bike-sharing Locations and stations",fi:"Kaupunkipyörien sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-access-conditions":{en:"Bridge access conditions",fi:"Siltojen käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-closures-and-access-conditions":{en:"Bridge closures and access conditions",fi:"Siltojen sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-availability":{en:"Car-hiring Availability",fi:"Autonvuokrauksen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-stations":{en:"Car-hiring Stations",fi:"Autonvuokrausasemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-availability":{en:"Car parking availability",fi:"Autojen pysäköinnin saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-locations-and-conditions":{en:"Car parking locations and conditions",fi:"Autojen pysäköintipaikat ja -olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-availability":{en:"Car-sharing Availability",fi:"Yhteiskäyttöautojen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-locations-and-stations":{en:"Car-sharing Locations and stations",fi:"Yhteiskäyttöautojen sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/common-fare-products":{en:"Common fare products",fi:"Yleiset lipputuotteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/connection-links":{en:"Connection links",fi:"Vaihtoyhteydet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/current-travel-times":{en:"Current travel times",fi:"Ajankohtaiset matka-ajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/cycle-network-data":{en:"Cycle network data",fi:"Pyöräilyverkon tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/direction-of-travel-on-reversible-lanes":{en:"Direction of travel on reversible lanes",fi:"Vaihtuvasuuntaisten kaistojen ajosuunta"},"https://w3id.org/mobilitydcat-ap/mobility-theme/disruptions-delays-cancellations":{en:"Disruptions, delays, cancellations",fi:"Häiriöt, viivästykset, peruutukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-overtaking-bans-on-heavy-goods-vehicles":{en:"Dynamic overtaking bans on heavy goods vehicles",fi:"Dynaamiset raskaiden ajoneuvojen ohituskiellot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-speed-limits":{en:"Dynamic speed limits",fi:"Dynaamiset nopeusrajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-traffic-signs-and-regulations":{en:"Dynamic traffic signs and regulations",fi:"Dynaamiset liikennemerkit ja -säännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-availability":{en:"E-scooter-sharing Availability",fi:"Yhteiskäyttöisten sähköpotkulautojen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-locations-and-stations":{en:"E-scooter-sharing Locations and stations",fi:"Yhteiskäyttöisten sähköpotkulautojen sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles":{en:"Environmental standards for vehicles",fi:"Ajoneuvojen ympäristöstandardit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/expected-delays":{en:"Expected delays",fi:"Tiedossa olevat viivästykset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/fares":{en:"Fares",fi:"Maksut ja tariffit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/filling-and-charging-stations":{en:"Filling and charging stations",fi:"Tankkaus- ja latausasemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-and-logistics":{en:"Freight and logistics",fi:"Rahti ja logistiikka"},"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-delivery-regulations":{en:"Freight delivery regulations",fi:"Rahdinkuljetusmääräykset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/general-information-for-trip-planning-":{en:"General information for trip-planning",fi:"Yleistä tietoa reittisuunnitteluun"},"https://w3id.org/mobilitydcat-ap/mobility-theme/geometry":{en:"Geometry",fi:"Geometria"},"https://w3id.org/mobilitydcat-ap/mobility-theme/gradients":{en:"Gradients",fi:"Kaltevuudet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/hours-of-operation":{en:"Hours of operation",fi:"Käyttöajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/identification-of-tolled-roads":{en:"Identification of tolled roads",fi:"Tietullin alaisten teiden yksilöiminen"},"https://w3id.org/mobilitydcat-ap/mobility-theme/junctions":{en:"Junctions",fi:"Liittymät"},"https://w3id.org/mobilitydcat-ap/mobility-theme/lane-closures-and-access-conditions":{en:"Lane closures and access conditions",fi:"Kaistojen sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-charging-points":{en:"Location and conditions of charging points",fi:"Latauspisteiden sijainnit ja olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-filling-stations":{en:"Location and conditions of filling stations",fi:"Tankkausasemien sijainnit ja olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-length-of-queues":{en:"Location and length of queues",fi:"Jonojen sijainti ja pituus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-delivery-areas":{en:"Location of delivery areas",fi:"Lastaus- ja purkausalueiden sijainti"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-tolling-stations":{en:"Location of tolling stations",fi:"Tietulliasemien sijainti"},"https://w3id.org/mobilitydcat-ap/mobility-theme/locations-and-stations":{en:"Locations and stations",fi:"Sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/long-term-road-works":{en:"Long-term road works",fi:"Pitkäaikaiset tietyöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-closures-diversions":{en:"Network closures/diversions",fi:"Verkon suljetut osat ja/tai kiertotiet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-detailed-attributes":{en:"Network detailed attributes",fi:"Verkon yksityiskohtaiset tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-geometry-and-lane-character":{en:"Network geometry and lane character",fi:"Verkkogeometria ja kaistojen luonne"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-topology-and-routes-lines":{en:"Network topology and routes/lines",fi:"Verkkotopologia ja reitit/linjat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/number-of-lanes":{en:"Number of lanes",fi:"Kaistojen määrä"},"https://w3id.org/mobilitydcat-ap/mobility-theme/operational-calendar":{en:"Operational Calendar",fi:"Operatiivinen kalenteri"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other":{en:"Other",fi:"Muu"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-access-restrictions-and-traffic-regulations":{en:"Other access restrictions and traffic regulations",fi:"Muut käyttörajoitukset ja liikennesäännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-static-traffic-signs":{en:"Other static traffic signs",fi:"Muut staattiset liikennemerkit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-temporary-traffic-management-measures-or-plans":{en:"Other temporary traffic management measures or plans",fi:"Muut tilapäiset liikenteenhallintatoimenpiteet tai -suunnitelmat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-traffic-regulations":{en:"Other traffic regulations",fi:"Muut liikennesäännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-costs":{en:"Parameters needed to calculate costs",fi:"Kustannusten laskemiseen tarvittavat parametrit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-environmental-factors":{en:"Parameters needed to calculate environmental factors",fi:"Ympäristötekijöiden laskemiseen tarvittavat parametrit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/park-and-ride-stops":{en:"Park and Ride stops",fi:"Julkisen liikenteen liityntäpysäköinti"},"https://w3id.org/mobilitydcat-ap/mobility-theme/parking-service-and-rest-area-information":{en:"Parking, service and rest area information",fi:"Pysäköinti-, palvelu- ja levähdysalueiden tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/passenger-classes":{en:"Passenger classes",fi:"Matkustajaluokat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods":{en:"Payment methods",fi:"Maksutavat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods-for-tolls":{en:"Payment methods for tolls",fi:"Tietullien maksutavat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-accessibility-facilities":{en:"Pedestrian accessibility facilities",fi:"Jalankulkijoiden esteettömyyttä tukevat välineet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-data":{en:"Pedestrian network data",fi:"Jalankulkuverkon tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-geometry":{en:"Pedestrian network geometry",fi:"Jalankulkuverkon geometria"},"https://w3id.org/mobilitydcat-ap/mobility-theme/permanent-access-restrictions":{en:"Permanent access restrictions",fi:"Pysyvät käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/planned-interchanges-between-scheduled-services":{en:"Planned interchanges between scheduled services",fi:"Suunnitellut vaihdot säännöllisten palvelujen välillä"},"https://w3id.org/mobilitydcat-ap/mobility-theme/points-of-interest":{en:"Points of interest",fi:"Kohdepisteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/poor-road-conditions":{en:"Poor road conditions",fi:"Huonokuntoiset tiet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/predicted-travel-times":{en:"Predicted travel times",fi:"Ennustetut matka-ajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/provider-data":{en:"Provider data",fi:"Palveluntarjoajan tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-non-scheduled-transport":{en:"Public transport non-scheduled transport",fi:"Joukkoliikenne, aikatauluttamaton"},"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-scheduled-transport":{en:"Public transport scheduled transport",fi:"Joukkoliikenne, säännöllinen"},"https://w3id.org/mobilitydcat-ap/mobility-theme/purchase-information":{en:"Purchase information",fi:"Ostotiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-estimated-departure-and-arrival-times":{en:"Real-time estimated departure and arrival times",fi:"Reaaliaikaiset arvioidut lähtö- ja saapumisajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data":{en:"Real-time traffic data",fi:"Reaaliaikaiset liikennetiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/reservation-and-purchase-options":{en:"Reservation and purchase options",fi:"Varaus- ja ostovaihtoehdot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-classification":{en:"Road classification",fi:"Tien luokitus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-closures-and-access-conditions":{en:"Road closures and access conditions",fi:"Teiden sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-events-and-conditions":{en:"Road events and conditions",fi:"Tieolosuhteet ja tapahtumat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-weather-conditions":{en:"Road weather conditions",fi:"Tieolosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-width":{en:"Road width",fi:"Teiden leveys"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-work-information":{en:"Road work information",fi:"Tietyötiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-availability":{en:"Service and rest area availability",fi:"Palvelu- ja levähdysalueiden saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-locations-and-conditions":{en:"Service and rest area locations and conditions",fi:"Palvelu- ja levähdysalueiden sijainnit ja olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/service-areas-and-service-times":{en:"Service areas and service times",fi:"Palvelualueet ja palveluajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/sharing-and-hiring-services":{en:"Sharing and Hiring Services",fi:"Vuokraus- ja yhteiskäyttöpalvelut"},"https://w3id.org/mobilitydcat-ap/mobility-theme/short-term-road-works":{en:"Short-term road works",fi:"Lyhytaikaiset tietyöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/special-fare-products":{en:"Special Fare Products",fi:"Erikoismaksutuotteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/speed":{en:"Speed",fi:"Nopeus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/speed-limits":{en:"Speed limits",fi:"Nopeusrajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/static-road-network-data":{en:"Static road network data",fi:"Staattiset tieverkon tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/static-traffic-signs-and-regulations":{en:"Static traffic signs and regulations",fi:"Staattiset liikennemerkit ja -säännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-accessibility-and-paths-within-facility":{en:"Stop facilities accessibility and paths within facility",fi:"Pysäkkipalveluiden esteettömyys ja reitit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-geometry-and-map-layout":{en:"Stop facilities geometry and map layout",fi:"Pysäkkipalveluiden geometria ja kartta"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-location-and-features":{en:"Stop facilities location and features",fi:"Pysäkkipalveluiden sijainti ja ominaisuudet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-status-of-features":{en:"Stop facilities status of features",fi:"Pysäkkipalveluiden ominaisuuksien tila"},"https://w3id.org/mobilitydcat-ap/mobility-theme/timetables-static":{en:"Timetables static",fi:"Aikataulut, staattiset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/toll-information":{en:"Toll information",fi:"Tietullitiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/topographic-places":{en:"Topographic places",fi:"Topografiset paikat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-circulation-plans":{en:"Traffic circulation plans",fi:"Liikennevirtasuunnitelmat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-data-at-border-crossings-to-third-countries":{en:"Traffic data at border crossings to third countries",fi:"Liikennetiedot rajanylityspaikoilla kolmansiin maihin"},"https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-volume":{en:"Traffic volume",fi:"Liikenteen määrä"},"https://w3id.org/mobilitydcat-ap/mobility-theme/transport-operators":{en:"Transport operators",fi:"Liikenteenharjoittajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-availability":{en:"Truck parking availability",fi:"Kuorma-autopysäköinnin saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-locations-and-conditions":{en:"Truck parking locations and conditions",fi:"Kuorma-autojen pysäköintipaikat ja -olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-access-conditions":{en:"Tunnel access conditions",fi:"Tunneleiden käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-closures-and-access-conditions":{en:"Tunnel closures and access conditions",fi:"Tunneleiden sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/vehicle-details":{en:"Vehicle details",fi:"Ajoneuvojen tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/waiting-time-at-border-crossings-to-non-eu-member-states":{en:"Waiting time at border crossings to non-EU Member States",fi:"Odotusaika rajanylityspaikoilla EU:n ulkopuolisiin maihin"},"https://w3id.org/mobilitydcat-ap/mobility-theme/waterways-and-water-bodies":{en:"Waterways and water bodies",fi:"Vesiväylät ja vesistöt"}};function w(t){return"string"==typeof t&&b.has(t)}const k={state:{},initialize(){g.apply(this),this.state={topMobilityTheme:this._getInitialMobilityTheme()};this._getTopMobilityThemeSelector().on("change",this._onTopMobilityThemeChanged),this._onStateUpdate(this._handleTopMobilityThemeChanged),this._subThemeSelectorViewUpdate(void 0,this.state)},teardown:function(){this._stateListeners=void 0},_getInitialMobilityTheme(){const t=this._getTopMobilityThemeSelector().val();return w(t)?t:void 0},_getInitialSubMobilityTheme(){const t=this._getInitialSubMobilityThemeSelector().val();return"string"==typeof(e=t)&&v.has(e)?t:void 0;var e},_getTopMobilityThemeSelector(){return this.$("#field-mobility_theme")},_getInitialSubMobilityThemeSelector(){return this.$("#mobility_theme_sub_value")},_getSubMobilityThemeSelector(){return this.$("#field-mobility_theme_sub")},_onTopMobilityThemeChanged(t){if(t.target instanceof HTMLSelectElement){const e=t.target.value;if(!w(e))throw new Error(`Invalid mobility theme: ${e}`);this._mergeState({topMobilityTheme:e})}},_stateChangedKeys(t,e){const i=new Set;for(const a in t)a in e?t[a]!==e[a]&&i.add(a):i.add(a);for(const a in e)a in t||i.add(a);return i},_triggerListeners(t,e){if(this._stateListeners)for(const i of this._stateListeners)i(t,e)},_updateState(t){const e=this.state;this.state=t;const i=this._stateChangedKeys(e,t);return this._triggerListeners(e,i),t},_mergeState(t){const e=this.state,i={...this.state,...t};this.state=i;const a=this._stateChangedKeys(e,i);return this._triggerListeners(e,a),i},_onStateUpdate(t){return this._stateListeners?this._stateListeners.push(t):this._stateListeners=[t],()=>{this._stateListeners&&(this._stateListeners=this._stateListeners.filter(e=>e!==t))}},_handleTopMobilityThemeChanged(t,e){e.has("topMobilityTheme")&&this._subThemeSelectorViewUpdate(t,this.state)},_subThemeSelectorViewUpdate(t,e){function i(t){return"object"==typeof t&&!!t.subMobilityThemeSelectorParent&&!!t.subMobilityThemeSelector}function a(){const t=this._getSubMobilityThemeSelector().parentsUntil("form").filter("div.form-group");"none"!==t.css("display")?t.css("display","none"):t.css("display","")}const o=void 0===t,s=t?.topMobilityTheme!==e.topMobilityTheme;if(o||s){if(e.topMobilityTheme){const t=f[e.topMobilityTheme].map(t=>t),o=this._getInitialSubMobilityTheme();if(t?.length>0){(function(){if(i(e)){e.subMobilityThemeSelectorParent.append(e.subMobilityThemeSelector),a.apply(this);const t={...e},i=new Set(["subMobilityThemeSelector","subMobilityThemeSelectorParent"]),o=Object.keys(t).reduce((e,a)=>(i.has(a)||(e[a]=t[a]),e),{});this._updateState(o)}}).apply(this);const s=function(t,e){const i=t.map(t=>{const i=document.createElement("option");i.value=t;const a=$("html").attr("lang")??"en";return i.text=_[t][a]??_[t].en,t===e&&(i.selected=!0),i}),a=document.createElement("option");return a.value="",a.text="",e||(a.selected=!0),i.unshift(a),i.sort((t,e)=>t.text.localeCompare(e.text)),i}.apply(this,[t,o]);return void function(t){this._getSubMobilityThemeSelector().empty().append(t)}.apply(this,[s])}}(function(){if(!i(e)){a.apply(this);const t=this._getSubMobilityThemeSelector().parent(),e=this._getSubMobilityThemeSelector().detach();this._mergeState({subMobilityThemeSelector:e,subMobilityThemeSelectorParent:t})}}).apply(this)}}};ckan.module("digitraffic_core_dataset_form_wrapper",k);const x={initialize(){g.apply(this);const t=window.matchMedia("(min-width: 768px)");t.addEventListener("change",this._handleMediaQueryChange),this._handleMediaQueryChange(t)},_handleMediaQueryChange(t){const e=$('[data-form-layout-wrapper="left"]'),i=$('[data-form-layout-wrapper="right"]'),a=e.length>0,o=i.length>0;if(t.matches){if(!a&&!o){const t=$(".left-1, .left-2"),e=$(".right-1, .right-2"),i="display: flex; flex-wrap: nowrap; gap: 1rem; flex-direction: column;",a=document.createElement("div"),o=document.createElement("div");a.setAttribute("data-form-layout-wrapper","left"),o.setAttribute("data-form-layout-wrapper","right"),a.style=i+" grid-area: left-1-start / left-1-start / left-2-end / left-2-end;",t.wrapAll(a),o.style=i+" grid-area: right-1-start / right-1-start / right-2-end / right-2-end;",e.wrapAll(o)}}else a&&o&&(e.children().unwrap(),i.children().unwrap())}};ckan.module("digitraffic_core_form_layout",x);const S={options:{is_url:!1,is_upload:!1,field_upload:"image_upload",field_url:"image_url",field_clear:"clear_upload",field_name:"name",upload_label:"",previous_upload:!1},field_url:$(),field_image:$(),field_url_input:$(),field_name:$(),field_clear:$(),label_location:$(),button_url:$(),button_upload:$(),fields:$(),is_data_resource:!1,previousUpload:!1,_nameIsDirty:!1,input:$(),initialize(){g.apply(this);const t=this.options,e='input[name="'+t.field_upload+'"]',i='input[name="'+t.field_url+'"]',a='input[name="'+t.field_clear+'"]',o='input[name="'+t.field_name+'"]';this.input=$(e,this.el),this.field_url=$(i,this.el).parents(".form-group"),this.field_image=this.input.parents(".form-group"),this.field_url_input=$("input",this.field_url),this.field_name=this.el.parents("form").find(o),this.label_location=$('label[for="field-image-url"]'),this.is_data_resource="url"===this.options.field_url&&"upload"===this.options.field_upload,this.previousUpload=this.options.previous_upload;const s=$(a,this.el);s.length>0&&s.parents(".form-group").remove(),this.field_clear=$('<input type="hidden" name="'+t.field_clear+'">').appendTo(this.el),this.button_upload=$('<a href="javascript:;" class="btn btn-secondary"><i class="fa fa-cloud-upload"></i>'+this._("Upload")+"</a>").insertAfter(this.input),this.previousUpload&&$('<div class="error-inline"><i class="fa fa-warning"></i> '+this._("Please select the file to upload again")+"</div>").appendTo(this.field_image);const n=this._("Remove");if($('<a href="javascript:;" class="btn btn-danger btn-remove-url">'+n+"</a>").prop("title",n).on("click",this._onRemove).insertBefore(this.field_url_input),$('label[for="field-image-upload"]').text(t.upload_label||this._("Image")),this.input.on("mouseover",this._onInputMouseOver).on("mouseout",this._onInputMouseOut).on("change",this._onInputChange).prop("title",this._("Upload a file on your computer")).css("width",this.button_upload.outerWidth()??0),this.fields=$("<i />").add(this.button_upload).add(this.input).add(this.field_url).add(this.field_image),this.field_name.on("change",this._onModifyName),this.field_name.val()&&(this._nameIsDirty=!0),t.is_url)this._showOnlyFieldUrl(),this._updateUrlLabel(this._("URL"));else if(t.is_upload){this._showOnlyFieldUrl(),this.field_url_input.prop("readonly",!0);const t=this._fileNameFromUpload(String(this.field_url_input.val())??"");this.field_url_input.val(t),this._updateUrlLabel(this._("File"))}else this._showOnlyButtons()},_fileNameFromUpload:function(t){return/^\/base\/images/.test(t)?t:t=(t=(t=t.substring(0,-1===t.indexOf("#")?t.length:t.indexOf("#"))).substring(0,-1===t.indexOf("?")?t.length:t.indexOf("?"))).substring(t.lastIndexOf("/")+1,t.length)},_updateUrlLabel:function(t){this.is_data_resource&&this.label_location.text(t)},_onRemove:function(){this._showOnlyButtons(),this.field_url_input.val(""),this.field_url_input.prop("readonly",!1),this.field_clear.val("true")},_onInputChange:function(){let t=this.input.val()??"".split(/^C:\\fakepath\\/).pop()??"";const e=!!document.DOCUMENT_NODE,i=!e&&!!window.StyleMedia;if(e||i){const e=String(t).match(/[^\\\/]+$/);t=e?e[0]:String(t)}this.field_url_input.val(t),this.field_url_input.prop("readonly",!0),this.field_clear.val(""),this._showOnlyFieldUrl(),this._autoName(String(t)),this._updateUrlLabel(this._("File"))},_showOnlyButtons:function(){this.fields.hide(),this.button_upload.add(this.field_image).add(this.input).show()},_showOnlyFieldUrl:function(){this.fields.hide(),this.field_url.show()},_onInputMouseOver:function(){this.button_upload.addClass("hover")},_onInputMouseOut:function(){this.button_upload.removeClass("hover")},_onModifyName:function(){this._nameIsDirty=!0},_onFromWebBlur:function(){const t=this.field_url_input.val()??"",e=String(t).match(/([^\/]+)\/?$/);e&&e[1]&&this._autoName(e[1])},_autoName:function(t){this._nameIsDirty||this.field_name.val(t)}};ckan.module("digitraffic_image_upload",S);const E={initialize(){g.apply(this)}};ckan.module("digitraffic_core_iri_fragment_inputs",E);const A={initialize(){g.apply(this);const t=this._getForm(),e=this._getFormInput(),i=this._getLanguageDropdown(),a=this._getLanguageOptions();i.on("click",this._toggleLanguageDropdownMouseOpen),i.on("keydown",this._toggleLanguageDropdownKeyboardOpen),a.each((i,a)=>{const o=$(a);o.on("click",()=>this._submitFormMouse(o,e,t)),o.on("keydown",i=>this._submitFormKeyboard(i,o,e,t))})},_toggleLanguageDropdownMouseOpen(t){t.target&&t.target.classList.toggle("open")},_toggleLanguageDropdownKeyboardOpen(t){"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),t.target&&t.target.classList.toggle("open"))},_submitFormMouse(t,e,i){const a=t.attr("data-value");e&&a&&e.val(a),i&&i.trigger("submit")},_submitFormKeyboard(t,e,i,a){if("Enter"===t.key||" "===t.key){const t=e.attr("data-value");i&&t&&i.val(t),a&&a.trigger("submit")}},_getForm(){return this.$("#language-menu-form")},_getFormInput(){return this.$("#language-option-hidden")},_getLanguageDropdown(){return this.$(".custom-language-dropdown")},_getLanguageOptions(){return this.$(".custom-language-option")}};ckan.module("digitraffic_core_language_menu",A);const M={initialize(){g.apply(this);this._getToggleButtons().children(".language-toggle-button").each((t,e)=>{const i=$(e),a=i.attr("id");i.on("click",t=>{t.preventDefault();this.$(`#field-${a}`).parent().parent().removeClass("hidden"),i.addClass("hidden")})});this._getCloseButtons().each((t,e)=>{const i=$(e),a=i.attr("id");i.on("click",t=>{t.preventDefault();$(`#${a}.language-toggle-button`).removeClass("hidden"),i.parent().parent().addClass("hidden");this.$(`#field-${a}`).val("")})})},_getToggleButtons(){return this.$(".language-toggle-buttons")},_getCloseButtons(){return this.$(".hide-language-input")}};ckan.module("digitraffic_core_language_toggle_buttons",M);const T={name:"fds-size-3",value:"24px"},C=class{get shadowRoot(){return this.__host.__shadowRoot}constructor(t){this.ariaActiveDescendantElement=null,this.ariaAtomic="",this.ariaAutoComplete="",this.ariaBrailleLabel="",this.ariaBrailleRoleDescription="",this.ariaBusy="",this.ariaChecked="",this.ariaColCount="",this.ariaColIndex="",this.ariaColIndexText="",this.ariaColSpan="",this.ariaControlsElements=null,this.ariaCurrent="",this.ariaDescribedByElements=null,this.ariaDescription="",this.ariaDetailsElements=null,this.ariaDisabled="",this.ariaErrorMessageElements=null,this.ariaExpanded="",this.ariaFlowToElements=null,this.ariaHasPopup="",this.ariaHidden="",this.ariaInvalid="",this.ariaKeyShortcuts="",this.ariaLabel="",this.ariaLabelledByElements=null,this.ariaLevel="",this.ariaLive="",this.ariaModal="",this.ariaMultiLine="",this.ariaMultiSelectable="",this.ariaOrientation="",this.ariaOwnsElements=null,this.ariaPlaceholder="",this.ariaPosInSet="",this.ariaPressed="",this.ariaReadOnly="",this.ariaRelevant="",this.ariaRequired="",this.ariaRoleDescription="",this.ariaRowCount="",this.ariaRowIndex="",this.ariaRowIndexText="",this.ariaRowSpan="",this.ariaSelected="",this.ariaSetSize="",this.ariaSort="",this.ariaValueMax="",this.ariaValueMin="",this.ariaValueNow="",this.ariaValueText="",this.role="",this.form=null,this.labels=[],this.states=new Set,this.validationMessage="",this.validity={},this.willValidate=!0,this.__host=t}checkValidity(){return console.warn("`ElementInternals.checkValidity()` was called on the server.This method always returns true."),!0}reportValidity(){return!0}setFormValue(){}setValidity(){}};
/**
   * @license
   * Copyright 2023 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
/**
   * @license
   * Copyright 2023 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var P,j,L,R,O,z,N,U,D,I,B,V,F=function(t,e,i,a,o){if("m"===a)throw new TypeError("Private method is not writable");if("a"===a&&!o)throw new TypeError("Private accessor was defined without a setter");if("function"==typeof e?t!==e||!o:!e.has(t))throw new TypeError("Cannot write private member to an object whose class did not declare it");return"a"===a?o.call(t,i):o?o.value=i:e.set(t,i),i},H=function(t,e,i,a){if("a"===i&&!a)throw new TypeError("Private accessor was defined without a getter");if("function"==typeof e?t!==e||!a:!e.has(t))throw new TypeError("Cannot read private member from an object whose class did not declare it");return"m"===i?a:"a"===i?a.call(t):a?a.value:e.get(t)};const W={__proto__:null,enumerable:!0};Object.freeze(W);const K=(I=class{constructor(t,e={}){if(P.set(this,!1),j.set(this,!1),L.set(this,!1),R.set(this,!1),O.set(this,Date.now()),z.set(this,!1),N.set(this,void 0),U.set(this,void 0),D.set(this,void 0),this.NONE=0,this.CAPTURING_PHASE=1,this.AT_TARGET=2,this.BUBBLING_PHASE=3,0===arguments.length)throw new Error("The type argument must be specified");if("object"!=typeof e||!e)throw new Error('The "options" argument must be an object');const{bubbles:i,cancelable:a,composed:o}=e;F(this,P,!!a,"f"),F(this,j,!!i,"f"),F(this,L,!!o,"f"),F(this,N,`${t}`,"f"),F(this,U,null,"f"),F(this,D,!1,"f")}initEvent(t,e,i){throw new Error("Method not implemented.")}stopImmediatePropagation(){this.stopPropagation()}preventDefault(){F(this,R,!0,"f")}get target(){return H(this,U,"f")}get currentTarget(){return H(this,U,"f")}get srcElement(){return H(this,U,"f")}get type(){return H(this,N,"f")}get cancelable(){return H(this,P,"f")}get defaultPrevented(){return H(this,P,"f")&&H(this,R,"f")}get timeStamp(){return H(this,O,"f")}composedPath(){return H(this,D,"f")?[H(this,U,"f")]:[]}get returnValue(){return!H(this,P,"f")||!H(this,R,"f")}get bubbles(){return H(this,j,"f")}get composed(){return H(this,L,"f")}get eventPhase(){return H(this,D,"f")?I.AT_TARGET:I.NONE}get cancelBubble(){return H(this,z,"f")}set cancelBubble(t){t&&F(this,z,!0,"f")}stopPropagation(){F(this,z,!0,"f")}get isTrusted(){return!1}},P=new WeakMap,j=new WeakMap,L=new WeakMap,R=new WeakMap,O=new WeakMap,z=new WeakMap,N=new WeakMap,U=new WeakMap,D=new WeakMap,I.NONE=0,I.CAPTURING_PHASE=1,I.AT_TARGET=2,I.BUBBLING_PHASE=3,I);Object.defineProperties(K.prototype,{initEvent:W,stopImmediatePropagation:W,preventDefault:W,target:W,currentTarget:W,srcElement:W,type:W,cancelable:W,defaultPrevented:W,timeStamp:W,composedPath:W,returnValue:W,bubbles:W,composed:W,eventPhase:W,cancelBubble:W,stopPropagation:W,isTrusted:W});const Y=(V=class extends K{constructor(t,e={}){super(t,e),B.set(this,void 0),F(this,B,e?.detail??null,"f")}initCustomEvent(t,e,i,a){throw new Error("Method not implemented.")}get detail(){return H(this,B,"f")}},B=new WeakMap,V);Object.defineProperties(Y.prototype,{detail:W});const G=K,q=Y;
/**
   * @license
   * Copyright 2024 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var Q;(Q=class{constructor(){this.STYLE_RULE=1,this.CHARSET_RULE=2,this.IMPORT_RULE=3,this.MEDIA_RULE=4,this.FONT_FACE_RULE=5,this.PAGE_RULE=6,this.NAMESPACE_RULE=10,this.KEYFRAMES_RULE=7,this.KEYFRAME_RULE=8,this.SUPPORTS_RULE=12,this.COUNTER_STYLE_RULE=11,this.FONT_FEATURE_VALUES_RULE=14,this.MARGIN_RULE=9,this.__parentStyleSheet=null,this.cssText=""}get parentRule(){return null}get parentStyleSheet(){return this.__parentStyleSheet}get type(){return 0}}).STYLE_RULE=1,Q.CHARSET_RULE=2,Q.IMPORT_RULE=3,Q.MEDIA_RULE=4,Q.FONT_FACE_RULE=5,Q.PAGE_RULE=6,Q.NAMESPACE_RULE=10,Q.KEYFRAMES_RULE=7,Q.KEYFRAME_RULE=8,Q.SUPPORTS_RULE=12,Q.COUNTER_STYLE_RULE=11,Q.FONT_FEATURE_VALUES_RULE=14,Q.MARGIN_RULE=9,
/**
   * @license
   * Copyright 2019 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
globalThis.Event??=G,globalThis.CustomEvent??=q;const Z=Symbol(),J=t=>"boolean"==typeof t?t:t?.capture??!1,X={__proto__:null,enumerable:!0};Object.freeze(X);class tt{constructor(){this.__eventListeners=new Map,this.__captureEventListeners=new Map}addEventListener(t,e,i){if(null==e)return;const a=J(i)?this.__captureEventListeners:this.__eventListeners;let o=a.get(t);if(void 0===o)o=new Map,a.set(t,o);else if(o.has(e))return;const s="object"==typeof i&&i?i:{};s.signal?.addEventListener("abort",()=>this.removeEventListener(t,e,i)),o.set(e,s??{})}removeEventListener(t,e,i){if(null==e)return;const a=J(i)?this.__captureEventListeners:this.__eventListeners,o=a.get(t);void 0!==o&&(o.delete(e),o.size||a.delete(t))}dispatchEvent(t){let e=this.__resolveFullEventPath();!t.composed&&this.__host&&(e=e.slice(0,e.indexOf(this.__host)));let i=!1,a=!1,o=G.NONE,s=null,n=null,r=null;const l=t.stopPropagation,d=t.stopImmediatePropagation;Object.defineProperties(t,{target:{get:()=>s??n,...X},srcElement:{get:()=>t.target,...X},currentTarget:{get:()=>r,...X},eventPhase:{get:()=>o,...X},composedPath:{value:()=>e,...X},stopPropagation:{value:()=>{i=!0,l.call(t)},...X},stopImmediatePropagation:{value:()=>{a=!0,d.call(t)},...X}});const h=(e,i,a)=>{"function"==typeof e?e(t):"function"==typeof e?.handleEvent&&e.handleEvent(t),i.once&&a.delete(e)},p=()=>(r=null,o=G.NONE,!t.defaultPrevented),c=e.slice().reverse();s=this.__host&&t.composed?null:this;const m=t=>{for(n=this;n.__host&&t.includes(n.__host);)n=n.__host};for(const e of c){s||n&&n!==e.__host||m(c.slice(c.indexOf(e))),r=e,o=e===t.target?G.AT_TARGET:G.CAPTURING_PHASE;const l=e.__captureEventListeners.get(t.type);if(l)for(const[t,e]of l)if(h(t,e,l),a)return p();if(i)return p()}const g=t.bubbles?e:[this];n=null;for(const e of g){s||n&&e!==n.__host||m(g.slice(0,g.indexOf(e)+1)),r=e,o=e===t.target?G.AT_TARGET:G.BUBBLING_PHASE;const l=e.__eventListeners.get(t.type);if(l)for(const[t,e]of l)if(h(t,e,l),a)return p();if(i)return p()}return p()}__resolveFullEventPath(){return this.__eventPathCache?this.__eventPathCache:this.__eventTargetParent?this.__eventPathCache=[this,...this.__eventTargetParent.__resolveFullEventPath()]:this.__eventPathCache=[this,st,gt]}}const et=new WeakMap,it=t=>{let e=et.get(t);return void 0===e&&et.set(t,e=new Map),e},at=class extends tt{getRootNode(t){if(t?.composed)return nt;const e=this.__host;return e?.__shadowRoot??nt}},ot=class extends at{get adoptedStyleSheets(){return[]}createTreeWalker(){return{}}createTextNode(){return{}}createElement(){return{}}},st=new ot,nt=st,rt=class extends at{constructor(t){if(super(),t!==Z)throw new TypeError("Illegal constructor");Object.assign(this,globalThis,{CustomElementRegistry:ct,customElements:mt,document:nt,Document:ot,Element:lt,EventTarget:tt,HTMLElement:dt,Node:at,ShadowRoot:pt,window:this,Window:rt})}},lt=class extends at{constructor(){super(...arguments),this.__shadowRootMode=null,this.__shadowRoot=null,this.__internals=null}get attributes(){return Array.from(it(this)).map(([t,e])=>({name:t,value:e}))}get shadowRoot(){return"closed"===this.__shadowRootMode?null:this.__shadowRoot}get localName(){return this.constructor.__localName}get tagName(){return this.localName?.toUpperCase()}setAttribute(t,e){it(this).set(t,String(e))}removeAttribute(t){it(this).delete(t)}toggleAttribute(t,e){return this.hasAttribute(t)?!(void 0===e||!e)||(this.removeAttribute(t),!1):!(void 0!==e&&!e)&&(this.setAttribute(t,""),!0)}hasAttribute(t){return it(this).has(t)}attachShadow(t){this.__shadowRootMode=t.mode;const e=new pt(Z,t);return e.__eventTargetParent=this,e.__host=this,this.__shadowRoot=e}attachInternals(){if(null!==this.__internals)throw new Error("Failed to execute 'attachInternals' on 'HTMLElement': ElementInternals for the specified element was already attached.");const t=new C(this);return this.__internals=t,t}getAttribute(t){return it(this).get(t)??null}},dt=class extends lt{},ht=dt,pt=class extends at{get host(){return this.__host}constructor(t,e){if(super(),t!=t)throw new TypeError("Illegal constructor");this.mode=e.mode}};globalThis.litServerRoot??=Object.defineProperty(new ht,"localName",{get:()=>"lit-server-root"});class ct{constructor(){this.__definitions=new Map,this.__reverseDefinitions=new Map,this.__pendingWhenDefineds=new Map}define(t,e){if(this.__definitions.has(t)){if("development"!==process.env.NODE_ENV)throw new Error(`Failed to execute 'define' on 'CustomElementRegistry': the name "${t}" has already been used with this registry`);console.warn(`'CustomElementRegistry' already has "${t}" defined. This may have been caused by live reload or hot module replacement in which case it can be safely ignored.\nMake sure to test your application with a production build as repeat registrations will throw in production.`)}if(this.__reverseDefinitions.has(e))throw new Error(`Failed to execute 'define' on 'CustomElementRegistry': the constructor has already been used with this registry for the tag name ${this.__reverseDefinitions.get(e)}`);e.__localName=t,this.__definitions.set(t,{ctor:e,observedAttributes:e.observedAttributes??[]}),this.__reverseDefinitions.set(e,t),this.__pendingWhenDefineds.get(t)?.resolve(e),this.__pendingWhenDefineds.delete(t)}get(t){const e=this.__definitions.get(t);return e?.ctor}getName(t){return this.__reverseDefinitions.get(t)??null}initialize(t){throw new Error("customElements.initialize is not currently supported in SSR. Please file a bug if you need it.")}upgrade(t){throw new Error("customElements.upgrade is not currently supported in SSR. Please file a bug if you need it.")}async whenDefined(t){const e=this.__definitions.get(t);if(e)return e.ctor;let i=this.__pendingWhenDefineds.get(t);return i||(i=function(){let t,e;return{promise:new Promise((i,a)=>{t=i,e=a}),resolve:t,reject:e}}(),this.__pendingWhenDefineds.set(t,i)),i.promise}}const mt=new ct,gt=new rt(Z),yt=globalThis,ut=yt.ShadowRoot&&(void 0===yt.ShadyCSS||yt.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,ft=Symbol(),bt=new WeakMap;let vt=class{constructor(t,e,i){if(this._$cssResult$=!0,i!==ft)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const e=this.t;if(ut&&void 0===t){const i=void 0!==e&&1===e.length;i&&(t=bt.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),i&&bt.set(e,t))}return t}toString(){return this.cssText}};const _t=t=>new vt("string"==typeof t?t:t+"",void 0,ft),wt=(t,...e)=>{const i=1===t.length?t[0]:e.reduce((e,i,a)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+t[a+1],t[0]);return new vt(i,t,ft)},$t=(t,e)=>{ut?t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet):e.forEach(e=>{const i=document.createElement("style"),a=yt.litNonce;void 0!==a&&i.setAttribute("nonce",a),i.textContent=e.cssText,t.appendChild(i)})},kt=ut||void 0===yt.CSSStyleSheet?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const i of t.cssRules)e+=i.cssText;return _t(e)})(t):t;
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */var xt,St;const Et=globalThis;null!==(xt=Et.customElements)&&void 0!==xt||(Et.customElements=mt);const At=Et.trustedTypes,Mt=At?At.emptyScript:"",Tt=Et.reactiveElementPolyfillSupport,Ct={toAttribute(t,e){switch(e){case Boolean:t=t?Mt:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let i=t;switch(e){case Boolean:i=null!==t;break;case Number:i=null===t?null:Number(t);break;case Object:case Array:try{i=JSON.parse(t)}catch(t){i=null}}return i}},Pt=(t,e)=>e!==t&&(e==e||t==t),jt={attribute:!0,type:String,converter:Ct,reflect:!1,hasChanged:Pt},Lt="finalized";let Rt=class extends(globalThis.HTMLElement??ht){constructor(){super(),this._$Ei=new Map,this.isUpdatePending=!1,this.hasUpdated=!1,this._$El=null,this._$Eu()}static addInitializer(t){var e;this.finalize(),(null!==(e=this.h)&&void 0!==e?e:this.h=[]).push(t)}static get observedAttributes(){this.finalize();const t=[];return this.elementProperties.forEach((e,i)=>{const a=this._$Ep(i,e);void 0!==a&&(this._$Ev.set(a,i),t.push(a))}),t}static createProperty(t,e=jt){if(e.state&&(e.attribute=!1),this.finalize(),this.elementProperties.set(t,e),!e.noAccessor&&!this.prototype.hasOwnProperty(t)){const i="symbol"==typeof t?Symbol():"__"+t,a=this.getPropertyDescriptor(t,i,e);void 0!==a&&Object.defineProperty(this.prototype,t,a)}}static getPropertyDescriptor(t,e,i){return{get(){return this[e]},set(a){const o=this[t];this[e]=a,this.requestUpdate(t,o,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)||jt}static finalize(){if(this.hasOwnProperty(Lt))return!1;this[Lt]=!0;const t=Object.getPrototypeOf(this);if(t.finalize(),void 0!==t.h&&(this.h=[...t.h]),this.elementProperties=new Map(t.elementProperties),this._$Ev=new Map,this.hasOwnProperty("properties")){const t=this.properties,e=[...Object.getOwnPropertyNames(t),...Object.getOwnPropertySymbols(t)];for(const i of e)this.createProperty(i,t[i])}return this.elementStyles=this.finalizeStyles(this.styles),!0}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const i=new Set(t.flat(1/0).reverse());for(const t of i)e.unshift(kt(t))}else void 0!==t&&e.push(kt(t));return e}static _$Ep(t,e){const i=e.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof t?t.toLowerCase():void 0}_$Eu(){var t;this._$E_=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$Eg(),this.requestUpdate(),null===(t=this.constructor.h)||void 0===t||t.forEach(t=>t(this))}addController(t){var e,i;(null!==(e=this._$ES)&&void 0!==e?e:this._$ES=[]).push(t),void 0!==this.renderRoot&&this.isConnected&&(null===(i=t.hostConnected)||void 0===i||i.call(t))}removeController(t){var e;null===(e=this._$ES)||void 0===e||e.splice(this._$ES.indexOf(t)>>>0,1)}_$Eg(){this.constructor.elementProperties.forEach((t,e)=>{this.hasOwnProperty(e)&&(this._$Ei.set(e,this[e]),delete this[e])})}createRenderRoot(){var t;const e=null!==(t=this.shadowRoot)&&void 0!==t?t:this.attachShadow(this.constructor.shadowRootOptions);return $t(e,this.constructor.elementStyles),e}connectedCallback(){var t;void 0===this.renderRoot&&(this.renderRoot=this.createRenderRoot()),this.enableUpdating(!0),null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostConnected)||void 0===e?void 0:e.call(t)})}enableUpdating(t){}disconnectedCallback(){var t;null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostDisconnected)||void 0===e?void 0:e.call(t)})}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$EO(t,e,i=jt){var a;const o=this.constructor._$Ep(t,i);if(void 0!==o&&!0===i.reflect){const s=(void 0!==(null===(a=i.converter)||void 0===a?void 0:a.toAttribute)?i.converter:Ct).toAttribute(e,i.type);this._$El=t,null==s?this.removeAttribute(o):this.setAttribute(o,s),this._$El=null}}_$AK(t,e){var i;const a=this.constructor,o=a._$Ev.get(t);if(void 0!==o&&this._$El!==o){const t=a.getPropertyOptions(o),s="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==(null===(i=t.converter)||void 0===i?void 0:i.fromAttribute)?t.converter:Ct;this._$El=o,this[o]=s.fromAttribute(e,t.type),this._$El=null}}requestUpdate(t,e,i){let a=!0;void 0!==t&&(((i=i||this.constructor.getPropertyOptions(t)).hasChanged||Pt)(this[t],e)?(this._$AL.has(t)||this._$AL.set(t,e),!0===i.reflect&&this._$El!==t&&(void 0===this._$EC&&(this._$EC=new Map),this._$EC.set(t,i))):a=!1),!this.isUpdatePending&&a&&(this._$E_=this._$Ej())}async _$Ej(){this.isUpdatePending=!0;try{await this._$E_}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){var t;if(!this.isUpdatePending)return;this.hasUpdated,this._$Ei&&(this._$Ei.forEach((t,e)=>this[e]=t),this._$Ei=void 0);let e=!1;const i=this._$AL;try{e=this.shouldUpdate(i),e?(this.willUpdate(i),null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostUpdate)||void 0===e?void 0:e.call(t)}),this.update(i)):this._$Ek()}catch(t){throw e=!1,this._$Ek(),t}e&&this._$AE(i)}willUpdate(t){}_$AE(t){var e;null===(e=this._$ES)||void 0===e||e.forEach(t=>{var e;return null===(e=t.hostUpdated)||void 0===e?void 0:e.call(t)}),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$Ek(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$E_}shouldUpdate(t){return!0}update(t){void 0!==this._$EC&&(this._$EC.forEach((t,e)=>this._$EO(e,this[e],t)),this._$EC=void 0),this._$Ek()}updated(t){}firstUpdated(t){}};
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var Ot;Rt[Lt]=!0,Rt.elementProperties=new Map,Rt.elementStyles=[],Rt.shadowRootOptions={mode:"open"},null==Tt||Tt({ReactiveElement:Rt}),(null!==(St=Et.reactiveElementVersions)&&void 0!==St?St:Et.reactiveElementVersions=[]).push("1.6.3");const zt=globalThis,Nt=zt.trustedTypes,Ut=Nt?Nt.createPolicy("lit-html",{createHTML:t=>t}):void 0,Dt="$lit$",It=`lit$${(Math.random()+"").slice(9)}$`,Bt="?"+It,Vt=`<${Bt}>`,Ft=void 0===zt.document?{createTreeWalker:()=>({})}:document,Ht=()=>Ft.createComment(""),Wt=t=>null===t||"object"!=typeof t&&"function"!=typeof t,Kt=Array.isArray,Yt="[ \t\n\f\r]",Gt=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,qt=/-->/g,Qt=/>/g,Zt=RegExp(`>|${Yt}(?:([^\\s"'>=/]+)(${Yt}*=${Yt}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),Jt=/'/g,Xt=/"/g,te=/^(?:script|style|textarea|title)$/i,ee=(t=>(e,...i)=>({_$litType$:t,strings:e,values:i}))(1),ie=Symbol.for("lit-noChange"),ae=Symbol.for("lit-nothing"),oe=new WeakMap,se=Ft.createTreeWalker(Ft,129,null,!1);function ne(t,e){if(!Array.isArray(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==Ut?Ut.createHTML(e):e}const re=(t,e)=>{const i=t.length-1,a=[];let o,s=2===e?"<svg>":"",n=Gt;for(let e=0;e<i;e++){const i=t[e];let r,l,d=-1,h=0;for(;h<i.length&&(n.lastIndex=h,l=n.exec(i),null!==l);)h=n.lastIndex,n===Gt?"!--"===l[1]?n=qt:void 0!==l[1]?n=Qt:void 0!==l[2]?(te.test(l[2])&&(o=RegExp("</"+l[2],"g")),n=Zt):void 0!==l[3]&&(n=Zt):n===Zt?">"===l[0]?(n=null!=o?o:Gt,d=-1):void 0===l[1]?d=-2:(d=n.lastIndex-l[2].length,r=l[1],n=void 0===l[3]?Zt:'"'===l[3]?Xt:Jt):n===Xt||n===Jt?n=Zt:n===qt||n===Qt?n=Gt:(n=Zt,o=void 0);const p=n===Zt&&t[e+1].startsWith("/>")?" ":"";s+=n===Gt?i+Vt:d>=0?(a.push(r),i.slice(0,d)+Dt+i.slice(d)+It+p):i+It+(-2===d?(a.push(void 0),e):p)}return[ne(t,s+(t[i]||"<?>")+(2===e?"</svg>":"")),a]};class le{constructor({strings:t,_$litType$:e},i){let a;this.parts=[];let o=0,s=0;const n=t.length-1,r=this.parts,[l,d]=re(t,e);if(this.el=le.createElement(l,i),se.currentNode=this.el.content,2===e){const t=this.el.content,e=t.firstChild;e.remove(),t.append(...e.childNodes)}for(;null!==(a=se.nextNode())&&r.length<n;){if(1===a.nodeType){if(a.hasAttributes()){const t=[];for(const e of a.getAttributeNames())if(e.endsWith(Dt)||e.startsWith(It)){const i=d[s++];if(t.push(e),void 0!==i){const t=a.getAttribute(i.toLowerCase()+Dt).split(It),e=/([.?@])?(.*)/.exec(i);r.push({type:1,index:o,name:e[2],strings:t,ctor:"."===e[1]?me:"?"===e[1]?ye:"@"===e[1]?ue:ce})}else r.push({type:6,index:o})}for(const e of t)a.removeAttribute(e)}if(te.test(a.tagName)){const t=a.textContent.split(It),e=t.length-1;if(e>0){a.textContent=Nt?Nt.emptyScript:"";for(let i=0;i<e;i++)a.append(t[i],Ht()),se.nextNode(),r.push({type:2,index:++o});a.append(t[e],Ht())}}}else if(8===a.nodeType)if(a.data===Bt)r.push({type:2,index:o});else{let t=-1;for(;-1!==(t=a.data.indexOf(It,t+1));)r.push({type:7,index:o}),t+=It.length-1}o++}}static createElement(t,e){const i=Ft.createElement("template");return i.innerHTML=t,i}}function de(t,e,i=t,a){var o,s,n,r;if(e===ie)return e;let l=void 0!==a?null===(o=i._$Co)||void 0===o?void 0:o[a]:i._$Cl;const d=Wt(e)?void 0:e._$litDirective$;return(null==l?void 0:l.constructor)!==d&&(null===(s=null==l?void 0:l._$AO)||void 0===s||s.call(l,!1),void 0===d?l=void 0:(l=new d(t),l._$AT(t,i,a)),void 0!==a?(null!==(n=(r=i)._$Co)&&void 0!==n?n:r._$Co=[])[a]=l:i._$Cl=l),void 0!==l&&(e=de(t,l._$AS(t,e.values),l,a)),e}class he{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){var e;const{el:{content:i},parts:a}=this._$AD,o=(null!==(e=null==t?void 0:t.creationScope)&&void 0!==e?e:Ft).importNode(i,!0);se.currentNode=o;let s=se.nextNode(),n=0,r=0,l=a[0];for(;void 0!==l;){if(n===l.index){let e;2===l.type?e=new pe(s,s.nextSibling,this,t):1===l.type?e=new l.ctor(s,l.name,l.strings,this,t):6===l.type&&(e=new fe(s,this,t)),this._$AV.push(e),l=a[++r]}n!==(null==l?void 0:l.index)&&(s=se.nextNode(),n++)}return se.currentNode=Ft,o}v(t){let e=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}}class pe{constructor(t,e,i,a){var o;this.type=2,this._$AH=ae,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=a,this._$Cp=null===(o=null==a?void 0:a.isConnected)||void 0===o||o}get _$AU(){var t,e;return null!==(e=null===(t=this._$AM)||void 0===t?void 0:t._$AU)&&void 0!==e?e:this._$Cp}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===(null==t?void 0:t.nodeType)&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=de(this,t,e),Wt(t)?t===ae||null==t||""===t?(this._$AH!==ae&&this._$AR(),this._$AH=ae):t!==this._$AH&&t!==ie&&this._(t):void 0!==t._$litType$?this.g(t):void 0!==t.nodeType?this.$(t):(t=>Kt(t)||"function"==typeof(null==t?void 0:t[Symbol.iterator]))(t)?this.T(t):this._(t)}k(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}$(t){this._$AH!==t&&(this._$AR(),this._$AH=this.k(t))}_(t){this._$AH!==ae&&Wt(this._$AH)?this._$AA.nextSibling.data=t:this.$(Ft.createTextNode(t)),this._$AH=t}g(t){var e;const{values:i,_$litType$:a}=t,o="number"==typeof a?this._$AC(t):(void 0===a.el&&(a.el=le.createElement(ne(a.h,a.h[0]),this.options)),a);if((null===(e=this._$AH)||void 0===e?void 0:e._$AD)===o)this._$AH.v(i);else{const t=new he(o,this),e=t.u(this.options);t.v(i),this.$(e),this._$AH=t}}_$AC(t){let e=oe.get(t.strings);return void 0===e&&oe.set(t.strings,e=new le(t)),e}T(t){Kt(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let i,a=0;for(const o of t)a===e.length?e.push(i=new pe(this.k(Ht()),this.k(Ht()),this,this.options)):i=e[a],i._$AI(o),a++;a<e.length&&(this._$AR(i&&i._$AB.nextSibling,a),e.length=a)}_$AR(t=this._$AA.nextSibling,e){var i;for(null===(i=this._$AP)||void 0===i||i.call(this,!1,!0,e);t&&t!==this._$AB;){const e=t.nextSibling;t.remove(),t=e}}setConnected(t){var e;void 0===this._$AM&&(this._$Cp=t,null===(e=this._$AP)||void 0===e||e.call(this,t))}}class ce{constructor(t,e,i,a,o){this.type=1,this._$AH=ae,this._$AN=void 0,this.element=t,this.name=e,this._$AM=a,this.options=o,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=ae}get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}_$AI(t,e=this,i,a){const o=this.strings;let s=!1;if(void 0===o)t=de(this,t,e,0),s=!Wt(t)||t!==this._$AH&&t!==ie,s&&(this._$AH=t);else{const a=t;let n,r;for(t=o[0],n=0;n<o.length-1;n++)r=de(this,a[i+n],e,n),r===ie&&(r=this._$AH[n]),s||(s=!Wt(r)||r!==this._$AH[n]),r===ae?t=ae:t!==ae&&(t+=(null!=r?r:"")+o[n+1]),this._$AH[n]=r}s&&!a&&this.j(t)}j(t){t===ae?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,null!=t?t:"")}}class me extends ce{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===ae?void 0:t}}const ge=Nt?Nt.emptyScript:"";class ye extends ce{constructor(){super(...arguments),this.type=4}j(t){t&&t!==ae?this.element.setAttribute(this.name,ge):this.element.removeAttribute(this.name)}}class ue extends ce{constructor(t,e,i,a,o){super(t,e,i,a,o),this.type=5}_$AI(t,e=this){var i;if((t=null!==(i=de(this,t,e,0))&&void 0!==i?i:ae)===ie)return;const a=this._$AH,o=t===ae&&a!==ae||t.capture!==a.capture||t.once!==a.once||t.passive!==a.passive,s=t!==ae&&(a===ae||o);o&&this.element.removeEventListener(this.name,this,a),s&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){var e,i;"function"==typeof this._$AH?this._$AH.call(null!==(i=null===(e=this.options)||void 0===e?void 0:e.host)&&void 0!==i?i:this.element,t):this._$AH.handleEvent(t)}}class fe{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){de(this,t)}}const be=zt.litHtmlPolyfillSupport;null==be||be(le,pe),(null!==(Ot=zt.litHtmlVersions)&&void 0!==Ot?Ot:zt.litHtmlVersions=[]).push("2.8.0");
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var ve,_e;class we extends Rt{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){var t,e;const i=super.createRenderRoot();return null!==(t=(e=this.renderOptions).renderBefore)&&void 0!==t||(e.renderBefore=i.firstChild),i}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,i)=>{var a,o;const s=null!==(a=null==i?void 0:i.renderBefore)&&void 0!==a?a:e;let n=s._$litPart$;if(void 0===n){const t=null!==(o=null==i?void 0:i.renderBefore)&&void 0!==o?o:null;s._$litPart$=n=new pe(e.insertBefore(Ht(),t),t,void 0,null!=i?i:{})}return n._$AI(t),n})(e,this.renderRoot,this.renderOptions)}connectedCallback(){var t;super.connectedCallback(),null===(t=this._$Do)||void 0===t||t.setConnected(!0)}disconnectedCallback(){var t;super.disconnectedCallback(),null===(t=this._$Do)||void 0===t||t.setConnected(!1)}render(){return ie}}we.finalized=!0,we._$litElement$=!0,null===(ve=globalThis.litElementHydrateSupport)||void 0===ve||ve.call(globalThis,{LitElement:we});const $e=globalThis.litElementPolyfillSupport;null==$e||$e({LitElement:we}),(null!==(_e=globalThis.litElementVersions)&&void 0!==_e?_e:globalThis.litElementVersions=[]).push("3.3.3");const ke=_t("var(--fds-radius-compact, 2px)"),xe=_t("var(--fds-style-elevation-200, 0px 6px 6px 0px rgba(0, 0, 0, 0.23), 0px 3px 6px 0px rgba(0, 0, 0, 0.16))"),Se=_t("var(--fds-typography-body-default-font-family, 'Public Sans')"),Ee=_t("var(--fds-typography-body-default-font-size, 16px)"),Ae=_t("var(--fds-typography-body-default-letter-spacing, 0px)"),Me=_t("var(--fds-typography-body-default-line-height, 150%)"),Te=_t("var(--fds-typography-body-default-font-weight, 400)"),Ce=_t("var(--fds-typography-body-default-display, inline-block)"),Pe=_t("var(--fds-typography-body-large-font-family, 'Public Sans')"),je=_t("var(--fds-typography-body-large-font-size, 18px)"),Le=_t("var(--fds-typography-body-large-letter-spacing, 0px)"),Re=_t("var(--fds-typography-body-large-line-height, 150%)"),Oe=_t("var(--fds-typography-body-large-font-weight, 400)"),ze=_t("var(--fds-typography-body-large-display, inline-block)"),Ne=_t("var(--fds-typography-body-micro-font-family, 'Public Sans')"),Ue=_t("var(--fds-typography-body-micro-font-size, 12px)"),De=_t("var(--fds-typography-body-micro-letter-spacing, 0px)"),Ie=_t("var(--fds-typography-body-micro-line-height, 150%)"),Be=_t("var(--fds-typography-body-micro-font-weight, 400)"),Ve=_t("var(--fds-typography-body-micro-display, inline-block)"),Fe=_t("var(--fds-typography-body-small-font-family, 'Public Sans')"),He=_t("var(--fds-typography-body-small-font-size, 14px)"),We=_t("var(--fds-typography-body-small-letter-spacing, 0px)"),Ke=_t("var(--fds-typography-body-small-line-height, 150%)"),Ye=_t("var(--fds-typography-body-small-font-weight, 400)"),Ge=_t("var(--fds-typography-body-small-display, inline-block)"),qe=_t("var(--fds-typography-emphasis-default-font-family, 'Public Sans')"),Qe=_t("var(--fds-typography-emphasis-default-font-size, 16px)"),Ze=_t("var(--fds-typography-emphasis-default-letter-spacing, 0px)"),Je=_t("var(--fds-typography-emphasis-default-line-height, 150%)"),Xe=_t("var(--fds-typography-emphasis-default-font-weight, 700)"),ti=_t("var(--fds-typography-emphasis-default-display, inline-block)"),ei=_t("var(--fds-typography-emphasis-large-font-family, 'Public Sans')"),ii=_t("var(--fds-typography-emphasis-large-font-size, 18px)"),ai=_t("var(--fds-typography-emphasis-large-letter-spacing, 0px)"),oi=_t("var(--fds-typography-emphasis-large-line-height, 150%)"),si=_t("var(--fds-typography-emphasis-large-font-weight, 700)"),ni=_t("var(--fds-typography-emphasis-large-display, inline-block)"),ri=_t("var(--fds-typography-emphasis-micro-font-family, 'Public Sans')"),li=_t("var(--fds-typography-emphasis-micro-font-size, 12px)"),di=_t("var(--fds-typography-emphasis-micro-letter-spacing, 0px)"),hi=_t("var(--fds-typography-emphasis-micro-line-height, 150%)"),pi=_t("var(--fds-typography-emphasis-micro-font-weight, 700)"),ci=_t("var(--fds-typography-emphasis-micro-display, inline-block)"),mi=_t("var(--fds-typography-emphasis-small-font-family, 'Public Sans')"),gi=_t("var(--fds-typography-emphasis-small-font-size, 14px)"),yi=_t("var(--fds-typography-emphasis-small-letter-spacing, 0px)"),ui=_t("var(--fds-typography-emphasis-small-line-height, 150%)"),fi=_t("var(--fds-typography-emphasis-small-font-weight, 700)"),bi=_t("var(--fds-typography-emphasis-small-display, inline-block)"),vi=_t("var(--fds-typography-heading-large-heading-3-font-family, 'Public Sans', 'PublicSans-Bold')"),_i=_t("var(--fds-typography-heading-large-heading-3-font-size, 40px)"),wi=_t("var(--fds-typography-heading-large-heading-3-letter-spacing, 0px)"),$i=_t("var(--fds-typography-heading-large-heading-3-line-height, 110%)"),ki=_t("var(--fds-typography-heading-large-heading-3-font-weight, 700)"),xi=_t("var(--fds-typography-heading-large-heading-3-display, inline-block)"),Si=_t("var(--fds-typography-heading-large-heading-4-font-family, 'Public Sans', 'PublicSans-Bold')"),Ei=_t("var(--fds-typography-heading-large-heading-4-font-size, 32px)"),Ai=_t("var(--fds-typography-heading-large-heading-4-letter-spacing, 0px)"),Mi=_t("var(--fds-typography-heading-large-heading-4-line-height, 110%)"),Ti=_t("var(--fds-typography-heading-large-heading-4-font-weight, 700)"),Ci=_t("var(--fds-typography-heading-large-heading-4-display, inline-block)"),Pi=_t("var(--fds-typography-heading-large-heading-5-font-family, 'Public Sans', 'PublicSans-Bold')"),ji=_t("var(--fds-typography-heading-large-heading-5-font-size, 28px)"),Li=_t("var(--fds-typography-heading-large-heading-5-letter-spacing, 0px)"),Ri=_t("var(--fds-typography-heading-large-heading-5-line-height, 110%)"),Oi=_t("var(--fds-typography-heading-large-heading-5-font-weight, 700)"),zi=_t("var(--fds-typography-heading-large-heading-5-display, inline-block)"),Ni=_t("var(--fds-typography-heading-large-heading-6-font-family, 'Public Sans', 'PublicSans-Bold')"),Ui=_t("var(--fds-typography-heading-large-heading-6-font-size, 20px)"),Di=_t("var(--fds-typography-heading-large-heading-6-letter-spacing, 0px)"),Ii=_t("var(--fds-typography-heading-large-heading-6-line-height, 110%)"),Bi=_t("var(--fds-typography-heading-large-heading-6-font-weight, 700)"),Vi=_t("var(--fds-typography-heading-large-heading-6-display, inline-block)"),Fi=_t("var(--fds-typography-heading-large-heading-1-font-family, 'Public Sans', 'PublicSans-Bold')"),Hi=_t("var(--fds-typography-heading-large-heading-1-font-size, 64px)"),Wi=_t("var(--fds-typography-heading-large-heading-1-letter-spacing, 0px)"),Ki=_t("var(--fds-typography-heading-large-heading-1-line-height, 110%)"),Yi=_t("var(--fds-typography-heading-large-heading-1-font-weight, 700)"),Gi=_t("var(--fds-typography-heading-large-heading-1-display, inline-block)"),qi=_t("var(--fds-typography-heading-large-heading-2-font-family, 'Public Sans', 'PublicSans-Bold')"),Qi=_t("var(--fds-typography-heading-large-heading-2-font-size, 48px)"),Zi=_t("var(--fds-typography-heading-large-heading-2-letter-spacing, 0px)"),Ji=_t("var(--fds-typography-heading-large-heading-2-line-height, 110%)"),Xi=_t("var(--fds-typography-heading-large-heading-2-font-weight, 700)"),ta=_t("var(--fds-typography-heading-large-heading-2-display, inline-block)"),ea=_t("var(--fds-typography-heading-small-heading-1-font-family, 'Public Sans', 'PublicSans-Bold')"),ia=_t("var(--fds-typography-heading-small-heading-1-font-size, 42px)"),aa=_t("var(--fds-typography-heading-small-heading-1-letter-spacing, 0px)"),oa=_t("var(--fds-typography-heading-small-heading-1-line-height, 110%)"),sa=_t("var(--fds-typography-heading-small-heading-1-font-weight, 700)"),na=_t("var(--fds-typography-heading-small-heading-1-display, inline-block)"),ra=_t("var(--fds-typography-heading-small-heading-2-font-family, 'Public Sans', 'PublicSans-Bold')"),la=_t("var(--fds-typography-heading-small-heading-2-font-size, 32px)"),da=_t("var(--fds-typography-heading-small-heading-2-letter-spacing, 0px)"),ha=_t("var(--fds-typography-heading-small-heading-2-line-height, 110%)"),pa=_t("var(--fds-typography-heading-small-heading-2-font-weight, 700)"),ca=_t("var(--fds-typography-heading-small-heading-2-display, inline-block)"),ma=_t("var(--fds-typography-heading-small-heading-3-font-family, 'Public Sans', 'PublicSans-Bold')"),ga=_t("var(--fds-typography-heading-small-heading-3-font-size, 28px)"),ya=_t("var(--fds-typography-heading-small-heading-3-letter-spacing, 0px)"),ua=_t("var(--fds-typography-heading-small-heading-3-line-height, 110%)"),fa=_t("var(--fds-typography-heading-small-heading-3-font-weight, 700)"),ba=_t("var(--fds-typography-heading-small-heading-3-display, inline-block)"),va=_t("var(--fds-typography-heading-small-heading-4-font-family, 'Public Sans', 'PublicSans-Bold')"),_a=_t("var(--fds-typography-heading-small-heading-4-font-size, 24px)"),wa=_t("var(--fds-typography-heading-small-heading-4-letter-spacing, 0px)"),$a=_t("var(--fds-typography-heading-small-heading-4-line-height, 110%)"),ka=_t("var(--fds-typography-heading-small-heading-4-font-weight, 700)"),xa=_t("var(--fds-typography-heading-small-heading-4-display, inline-block)"),Sa=_t("var(--fds-typography-heading-small-heading-5-font-family, 'Public Sans', 'PublicSans-Bold')"),Ea=_t("var(--fds-typography-heading-small-heading-5-font-size, 18px)"),Aa=_t("var(--fds-typography-heading-small-heading-5-letter-spacing, 0px)"),Ma=_t("var(--fds-typography-heading-small-heading-5-line-height, 110%)"),Ta=_t("var(--fds-typography-heading-small-heading-5-font-weight, 700)"),Ca=_t("var(--fds-typography-heading-small-heading-5-display, inline-block)"),Pa=_t("var(--fds-typography-heading-small-heading-6-font-family, 'Public Sans', 'PublicSans-Bold')"),ja=_t("var(--fds-typography-heading-small-heading-6-font-size, 16px)"),La=_t("var(--fds-typography-heading-small-heading-6-letter-spacing, 0px)"),Ra=_t("var(--fds-typography-heading-small-heading-6-line-height, 110%)"),Oa=_t("var(--fds-typography-heading-small-heading-6-font-weight, 700)"),za=_t("var(--fds-typography-heading-small-heading-6-display, inline-block)"),Na=_t("var(--fds-typography-link-large-font-family, 'Public Sans')"),Ua=_t("var(--fds-typography-link-large-font-size, 18px)"),Da=_t("var(--fds-typography-link-large-letter-spacing, 0px)"),Ia=_t("var(--fds-typography-link-large-line-height, 150%)"),Ba=_t("var(--fds-typography-link-large-font-weight, 400)"),Va=_t("var(--fds-typography-link-large-text-decoration, underline)"),Fa=_t("var(--fds-typography-link-large-display, inline-block)"),Ha=_t("var(--fds-typography-link-micro-font-family, 'Public Sans')"),Wa=_t("var(--fds-typography-link-micro-font-size, 12px)"),Ka=_t("var(--fds-typography-link-micro-letter-spacing, 0px)"),Ya=_t("var(--fds-typography-link-micro-line-height, 150%)"),Ga=_t("var(--fds-typography-link-micro-font-weight, 400)"),qa=_t("var(--fds-typography-link-micro-text-decoration, underline)"),Qa=_t("var(--fds-typography-link-micro-display, inline-block)"),Za=_t("var(--fds-typography-link-small-font-family, 'Public Sans')"),Ja=_t("var(--fds-typography-link-small-font-size, 14px)"),Xa=_t("var(--fds-typography-link-small-letter-spacing, 0px)"),to=_t("var(--fds-typography-link-small-line-height, 150%)"),eo=_t("var(--fds-typography-link-small-font-weight, 400)"),io=_t("var(--fds-typography-link-small-text-decoration, underline)"),ao=_t("var(--fds-typography-link-small-display, inline-block)"),oo=_t("var(--fds-typography-link-default-font-family, 'Public Sans')"),so=_t("var(--fds-typography-link-default-font-size, 16px)"),no=_t("var(--fds-typography-link-default-letter-spacing, 0px)"),ro=_t("var(--fds-typography-link-default-line-height, 150%)"),lo=_t("var(--fds-typography-link-default-font-weight, 400)"),ho=_t("var(--fds-typography-link-default-text-decoration, underline)"),po=_t("var(--fds-typography-link-default-display, inline-block)"),co=_t("var(--fds-typography-ui-helper-font-family, 'Public Sans', 'PublicSans-Regular')"),mo=_t("var(--fds-typography-ui-helper-font-size, 15px)"),go=_t("var(--fds-typography-ui-helper-letter-spacing, 0px)"),yo=_t("var(--fds-typography-ui-helper-line-height, 100%)"),uo=_t("var(--fds-typography-ui-helper-font-weight, 400)"),fo=_t("var(--fds-typography-ui-helper-display, inline-block)"),bo=_t("var(--fds-typography-ui-id-font-family, 'Roboto Mono')"),vo=_t("var(--fds-typography-ui-id-font-size, 13px)"),_o=_t("var(--fds-typography-ui-id-letter-spacing, 0px)"),wo=_t("var(--fds-typography-ui-id-line-height, 100%)"),$o=_t("var(--fds-typography-ui-id-font-weight, 700)"),ko=_t("var(--fds-typography-ui-id-display, inline-block)"),xo=_t("var(--fds-typography-ui-label-font-family, 'Public Sans', 'PublicSans-Medium')"),So=_t("var(--fds-typography-ui-label-font-size, 16px)"),Eo=_t("var(--fds-typography-ui-label-letter-spacing, 0px)"),Ao=_t("var(--fds-typography-ui-label-line-height, 22px)"),Mo=_t("var(--fds-typography-ui-label-font-weight, 500)"),To=_t("var(--fds-typography-ui-label-display, inline-block)"),Co=_t("var(--fds-typography-ui-placeholder-font-family, 'Public Sans', 'PublicSans-Medium')"),Po=_t("var(--fds-typography-ui-placeholder-font-size, 16px)"),jo=_t("var(--fds-typography-ui-placeholder-letter-spacing, 0px)"),Lo=_t("var(--fds-typography-ui-placeholder-line-height, 100%)"),Ro=_t("var(--fds-typography-ui-placeholder-font-weight, 500)"),Oo=_t("var(--fds-typography-ui-placeholder-display, inline-block)"),zo=_t("var(--fds-typography-ui-tag-font-family, 'Public Sans', 'PublicSans-Bold')"),No=_t("var(--fds-typography-ui-tag-font-size, 16px)"),Uo=_t("var(--fds-typography-ui-tag-letter-spacing, 0px)"),Do=_t("var(--fds-typography-ui-tag-line-height, 100%)"),Io=_t("var(--fds-typography-ui-tag-font-weight, 700)"),Bo=_t("var(--fds-typography-ui-tag-display, inline-block)"),Vo=_t("var(--fds-color-brand-black, #000000)"),Fo=_t("var(--fds-color-brand-white, #ffffff)"),Ho=_t("var(--fds-color-danger-200, #e55636)"),Wo=_t("var(--fds-color-interactive-100, #90cefe)"),Ko=_t("var(--fds-color-interactive-200, #1777f8)"),Yo=_t("var(--fds-color-neutral-50, #F6F6F6)"),Go=_t("var(--fds-color-neutral-100, #cdcdd7)"),qo=_t("var(--fds-color-neutral-200, #9696aa)"),Qo=_t("var(--fds-color-text-300, #9696aa)"),Zo=_t("var(--fds-color-text-1000, #000000)");wt`
  .body-default-text {
    display: ${Ce};
    font-family: ${Se};
    font-size: ${Ee};
    font-weight: ${Te};
    letter-spacing: ${Ae};
    line-height: ${Me};
  }
`,wt`
  .body-large-text {
    display: ${ze};
    font-family: ${Pe};
    font-size: ${je};
    font-weight: ${Oe};
    letter-spacing: ${Le};
    line-height: ${Re};
  }
`,wt`
  .body-micro-text {
    display: ${Ve};
    font-family: ${Ne};
    font-size: ${Ue};
    font-weight: ${Be};
    letter-spacing: ${De};
    line-height: ${Ie};
  }
`,wt`
  .body-small-text {
    display: ${Ge};
    font-family: ${Fe};
    font-size: ${He};
    font-weight: ${Ye};
    letter-spacing: ${We};
    line-height: ${Ke};
  }
`,wt`
  .emphasis-default-text {
    display: ${ti};
    font-family: ${qe};
    font-size: ${Qe};
    font-weight: ${Xe};
    letter-spacing: ${Ze};
    line-height: ${Je};
  }
`,wt`
  .emphasis-large-text {
    display: ${ni};
    font-family: ${ei};
    font-size: ${ii};
    font-weight: ${si};
    letter-spacing: ${ai};
    line-height: ${oi};
  }
`,wt`
  .emphasis-micro-text {
    display: ${ci};
    font-family: ${ri};
    font-size: ${li};
    font-weight: ${pi};
    letter-spacing: ${di};
    line-height: ${hi};
  }
`,wt`
  .emphasis-small-text {
    display: ${bi};
    font-family: ${mi};
    font-size: ${gi};
    font-weight: ${fi};
    letter-spacing: ${yi};
    line-height: ${ui};
  }
`,wt`
  .heading-large-1-text {
    display: ${Gi};
    font-family: ${Fi};
    font-size: ${Hi};
    font-weight: ${Yi};
    letter-spacing: ${Wi};
    line-height: ${Ki};
  }
`,wt`
  .heading-large-2-text {
    display: ${ta};
    font-family: ${qi};
    font-size: ${Qi};
    font-weight: ${Xi};
    letter-spacing: ${Zi};
    line-height: ${Ji};
  }
`,wt`
  .heading-large-3-text {
    display: ${xi};
    font-family: ${vi};
    font-size: ${_i};
    font-weight: ${ki};
    letter-spacing: ${wi};
    line-height: ${$i};
  }
`,wt`
  .heading-large-4-text {
    display: ${Ci};
    font-family: ${Si};
    font-size: ${Ei};
    font-weight: ${Ti};
    letter-spacing: ${Ai};
    line-height: ${Mi};
  }
`,wt`
  .heading-large-5-text {
    display: ${zi};
    font-family: ${Pi};
    font-size: ${ji};
    font-weight: ${Oi};
    letter-spacing: ${Li};
    line-height: ${Ri};
  }
`,wt`
  .heading-large-6-text {
    display: ${Vi};
    font-family: ${Ni};
    font-size: ${Ui};
    font-weight: ${Bi};
    letter-spacing: ${Di};
    line-height: ${Ii};
  }
`,wt`
  .heading-small-1-text {
    display: ${na};
    font-family: ${ea};
    font-size: ${ia};
    font-weight: ${sa};
    letter-spacing: ${aa};
    line-height: ${oa};
  }
`,wt`
  .heading-small-2-text {
    display: ${ca};
    font-family: ${ra};
    font-size: ${la};
    font-weight: ${pa};
    letter-spacing: ${da};
    line-height: ${ha};
  }
`,wt`
  .heading-small-3-text {
    display: ${ba};
    font-family: ${ma};
    font-size: ${ga};
    font-weight: ${fa};
    letter-spacing: ${ya};
    line-height: ${ua};
  }
`,wt`
  .heading-small-4-text {
    display: ${xa};
    font-family: ${va};
    font-size: ${_a};
    font-weight: ${ka};
    letter-spacing: ${wa};
    line-height: ${$a};
  }
`,wt`
  .heading-small-5-text {
    display: ${Ca};
    font-family: ${Sa};
    font-size: ${Ea};
    font-weight: ${Ta};
    letter-spacing: ${Aa};
    line-height: ${Ma};
  }
`,wt`
  .heading-small-6-text {
    display: ${za};
    font-family: ${Pa};
    font-size: ${ja};
    font-weight: ${Oa};
    letter-spacing: ${La};
    line-height: ${Ra};
  }
`,wt`
  .link-default-text {
    display: ${po};
    font-family: ${oo};
    font-size: ${so};
    font-weight: ${lo};
    letter-spacing: ${no};
    line-height: ${ro};
    text-decoration: ${ho};
  }
`,wt`
  .link-large-text {
    display: ${Fa};
    font-family: ${Na};
    font-size: ${Ua};
    font-weight: ${Ba};
    letter-spacing: ${Da};
    line-height: ${Ia};
    text-decoration: ${Va};
  }
`,wt`
  .link-micro-text {
    display: ${Qa};
    font-family: ${Ha};
    font-size: ${Wa};
    font-weight: ${Ga};
    letter-spacing: ${Ka};
    line-height: ${Ya};
    text-decoration: ${qa};
  }
`,wt`
  .link-small-text {
    display: ${ao};
    font-family: ${Za};
    font-size: ${Ja};
    font-weight: ${eo};
    letter-spacing: ${Xa};
    line-height: ${to};
    text-decoration: ${io};
  }
`,wt`
  .ui-helper-text {
    display: ${fo};
    font-family: ${co};
    font-size: ${mo};
    font-weight: ${uo};
    letter-spacing: ${go};
    line-height: ${yo};
  }
`,wt`
  .ui-id-text {
    display: ${ko};
    font-family: ${bo};
    font-size: ${vo};
    font-weight: ${$o};
    letter-spacing: ${_o};
    line-height: ${wo};
  }
`;const Jo=wt`
  .ui-label-text {
    display: ${To};
    font-family: ${xo};
    font-size: ${So};
    font-weight: ${Mo};
    letter-spacing: ${Eo};
    line-height: ${Ao};
  }
`;wt`
  .ui-placeholder-text {
    display: ${Oo};
    font-family: ${Co};
    font-size: ${Po};
    font-weight: ${Ro};
    letter-spacing: ${jo};
    line-height: ${Lo};
  }
`,wt`
  .ui-tag-text {
    display: ${Bo};
    font-family: ${zo};
    font-size: ${No};
    font-weight: ${Io};
    letter-spacing: ${Uo};
    line-height: ${Do};
  }
`
/**
   * @license
   * Copyright 2018 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */;const Xo=(t,e)=>"method"===e.kind&&e.descriptor&&!("value"in e.descriptor)?{...e,finisher(i){i.createProperty(e.key,t)}}:{kind:"field",key:Symbol(),placement:"own",descriptor:{},originalKey:e.key,initializer(){"function"==typeof e.initializer&&(this[e.key]=e.initializer.call(this))},finisher(i){i.createProperty(e.key,t)}};
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */function ts(t){return(e,i)=>void 0!==i?((t,e,i)=>{e.constructor.createProperty(i,t)})(t,e,i):Xo(t,e)}
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
/**
   * @license
   * Copyright 2021 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var es;null===(es=globalThis.HTMLSlotElement)||void 0===es||es.prototype.assignedElements;var is=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};class as extends CustomEvent{constructor(t){super("select",{detail:t,bubbles:!0,cancelable:!0,composed:!1})}}class os extends we{constructor(){super(),this.options=[],this.disabled=!1,this.error=!1,this.multiple=!1,this.required=!1,this.addEventListener("blur",()=>this.getButton().ariaExpanded="false"),this._internals=this.attachInternals()}firstUpdated(){this.tabIndex=0,this.setValidity(),this.multiple&&this.setMultipleHeaderContent(),this.setFormValue()}render(){const t=t=>ee`
      <li
        @click=${()=>this.handleSelect(t)}
        @keypress=${e=>this.handleKeypress(e,t)}
        class=${`ui-label-text option ${this.getOptionCssClass(t)}`}
        tabindex=${0}
        aria-selected=${this.value===t}
      >
        ${this.getLabel(t)}
      </li>
    `,e=t=>ee`
      <li>
        <label class="ui-label-text option option-multiple ${this.getOptionCssClass(t)}">
          <fds-checkbox
            @select="${()=>this.handleMultiSelect(t)}"
            ?checked=${!!Array.isArray(this.value)&&this.value.some(e=>e.value===t.value)}
          >
          </fds-checkbox>
          ${this.getLabel(t)}
        </label>
      </li>
    `,i=ee`
      <ul
        part="options-list"
        id="options-list"
        role="listbox"
        aria-label="options"
        class="options-list"
        aria-multiselectable="true"
      >
        ${this.options.map(i=>this.multiple?e(i):t(i))}
      </ul>
    `,a=0===this.renderRoot.children.length;return ee`
      <div class="dropdown-wrapper">
        <button
          @click=${()=>{const t=this.getButton();t.ariaExpanded=(!("true"===t.ariaExpanded)).toString()}}
          ?disabled=${this.disabled}
          class=${`ui-label-text ${this.getButtonCssClass()}`}
          role="combobox"
          aria-controls="options-list"
          aria-expanded=${(t=>null!=t?t:ae)(a?"false":this.getButton().ariaExpanded)}
        >
          ${this.multiple?(()=>{const t=this.value,e=ee`<div>${this.placeholder||""}</div>`;if(null==t)return e;if(!Array.isArray(t))throw new Error("Selected options should be an array when multiple is true");return 0===t.length?e:ee`
        <div class="selected-options-container">
          <div class="selected-options">
            ${t.map(t=>ee` <span class="selected-tag">${this.getLabel(t)}</span> `)}
          </div>
          <span class="overflow-counter"></span>
        </div>
      `})():(()=>{var t;return ee` <div>${null!==(t=this.getLabel(this.value))&&void 0!==t?t:this.placeholder}</div> `})()}
          <fds-icon icon="chevron-up"></fds-icon>
          <fds-icon icon="chevron-down"></fds-icon>
        </button>
        ${i}
      </div>
    `}setMultipleHeaderContent(){const t=this.renderRoot.querySelector(".selected-options-container"),e=this.renderRoot.querySelector(".selected-options"),i=this.renderRoot.querySelector(".overflow-counter");if(!t||!e||!i)return;const a=Array.from(e.querySelectorAll(".selected-tag"));let o=0;const s=t.clientWidth-30;let n=0;a.forEach(t=>{const e=t;n+=e.offsetWidth;const i=e.querySelector("fds-icon");i&&(n+=parseInt(i.size.value)),n>s?(e.classList.add("hidden"),o++):e.classList.remove("hidden")}),o>0?(i.classList.remove("hidden"),i.textContent=`+${o}`):(i.textContent="",i.classList.add("hidden"))}updated(){this.setMultipleHeaderContent()}handleKeypress(t,e){"Enter"===t.key&&this.handleSelect(e)}getButton(){const t=this.renderRoot.querySelector("button");if(null===t)throw new Error("Button element not found");return t}handleSelect(t){this.getButton().ariaExpanded="false",this.value=t,this.setValidity(),this.setFormValue(),this.dispatchEvent(new as(t))}handleMultiSelect(t){const e=this.getValues();this.value=e.length>0?e:void 0,this.setValidity(),this.setFormValue(),this.dispatchEvent(new as(t))}getLabel(t){if(!t)return null;if(Array.isArray(t)){if(0===t.length)return null;t=t[0]}const e=ee`<span class="label">${t.label}</span>`;return t.icon?ee`<span class="icon-label"><fds-icon .icon=${t.icon}></fds-icon>${e}</span>`:e}getValues(){var t;const e=t=>this.options.find(e=>e.label===t);let i=[];if(this.multiple){const t=this.renderRoot.querySelectorAll("fds-checkbox");i=Array.from(t).filter(t=>t.checked).map(t=>{if(null===t.labels||null===t.labels[0].textContent)return;const i=t.labels[0].textContent.trim();return e(i)}).filter(t=>void 0!==t)}else{const a=this.renderRoot.querySelectorAll("li"),o=Array.from(a).find(t=>"true"===t.getAttribute("aria-selected"));if(void 0!==o){const a=null===(t=o.textContent)||void 0===t?void 0:t.trim();if(void 0!==a){const t=e(a);i=t?[t]:[]}}}return structuredClone(i)}getButtonCssClass(){return this.error?"error":!this.value&&this.placeholder?"placeholder":""}getOptionCssClass(t){return this.value===t?"selected":""}checkValidity(){return this._internals.checkValidity()}reportValidity(){return this._internals.reportValidity()}get labels(){return this._internals.labels}get validity(){return this._internals.validity}get validationMessage(){return this._internals.validationMessage}setValidity(){const t=!!this.required&&void 0===this.value;this._internals.setValidity({valueMissing:t,customError:this.error},"Invalid state")}setFormValue(){const t=this.name;if(void 0!==t){const e=new FormData;this.getValues().forEach(i=>{i.value&&e.append(t,i.value.toString())}),this._internals.setFormValue(e)}}}os.formAssociated=!0,os.shadowRootOptions={...we.shadowRootOptions,delegatesFocus:!0},os.styles=[Jo,wt`
      :host {
        width: 100%;
        position: relative;
        --fds-typography-ui-label-display: flex;
        --counter-width: 30px;
      }

      button {
        cursor: pointer;
        box-sizing: border-box;
        display: inline-flex;
        flex-direction: row;
        justify-content: space-between;
        align-items: center;
        white-space: nowrap;

        width: 100%;
        /* TODO: what values? */
        height: 48px;
        padding-left: 16px;
        padding-right: 8px;
        gap: 10px;

        background-color: ${Fo};
        border: 1px solid ${qo};
      }

      button:disabled {
        cursor: default;
        background-color: ${Yo};
        color: ${Qo};
      }

      button:disabled .chevron {
        color: ${Qo};
      }

      button.placeholder {
        color: ${Qo};
      }

      button.error {
        color: ${Ho};
        border: 3px solid ${Ho};
      }

      .selected-options-container {
        display: flex;
        align-items: center;
        overflow: hidden;
        width: 100%;
      }

      .selected-options {
        display: flex;
        flex-wrap: nowrap;
        overflow: hidden;
        width: calc(100% - var(--counter-width));
      }

      .selected-tag {
        white-space: nowrap;
        background: ${Go};
        padding: 2px 6px;
        margin-right: 4px;
        border-radius: 4px;
      }

      .hidden {
        visibility: hidden;
      }

      .overflow-counter {
        min-width: 24px;
      }

      .options-list {
        cursor: pointer;
        display: flex;
        flex-direction: column;
        flex-wrap: nowrap;
        position: relative;
        z-index: 1;
        overflow-y: scroll;
        max-height: 80vh;
        box-shadow: ${xe};
        padding: 0;
        list-style: none;
        margin: 0;
      }

      .dropdown-wrapper [aria-expanded='false'] ~ .options-list {
        display: none;
      }

      .dropdown-wrapper [aria-expanded='false'] fds-icon[icon='chevron-up'] {
        display: none;
      }

      .dropdown-wrapper [aria-expanded='true'] ~ .options-list {
        display: flex;
      }

      .dropdown-wrapper [aria-expanded='true'] fds-icon[icon='chevron-down'] {
        display: none;
      }

      fds-icon {
        position: static;
        color: ${Zo};
      }

      .icon-label {
        display: flex;
        align-items: center;
        overflow: hidden;

        gap: 0.5em;
      }

      .label {
        text-overflow: ellipsis;
        overflow: hidden;
      }

      .option {
        flex: 1 0 auto;
        display: flex;
        align-items: center;
        white-space: nowrap;

        /* TODO: what values? */
        height: 56px;
        padding-left: 16px;
        padding-right: 8px;

        background-color: ${Fo};
        border-bottom: 1px solid ${qo};

        &.option-multiple {
          cursor: pointer;
          gap: 10px;
          flex-wrap: nowrap;
        }
      }

      .option:hover {
        /* TODO: what color? */
        background-color: ${Wo};
      }

      .option.selected {
        /* TODO: what color? */
        background-color: ${Ko};
      }
    `],is([ts({type:Array})],os.prototype,"options",void 0),is([ts({type:Boolean})],os.prototype,"disabled",void 0),is([ts({type:Boolean})],os.prototype,"error",void 0),is([ts()],os.prototype,"placeholder",void 0),is([ts({type:Object})],os.prototype,"value",void 0),is([ts({type:Boolean})],os.prototype,"multiple",void 0),is([ts({type:Boolean})],os.prototype,"required",void 0),is([ts()],os.prototype,"name",void 0);
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */
const ss=(t,e,i=[])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",t);return Object.keys(e).forEach(t=>{a.setAttribute(t,String(e[t]))}),i.length&&i.forEach(t=>{const e=ss(...t);a.appendChild(e)}),a};
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */
const ns={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */var rs=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};const ls={"alert-circle":["svg",ns,[["circle",{cx:"12",cy:"12",r:"10"}],["line",{x1:"12",x2:"12",y1:"8",y2:"12"}],["line",{x1:"12",x2:"12.01",y1:"16",y2:"16"}]]],"alert-triangle":["svg",ns,[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"}],["path",{d:"M12 9v4"}],["path",{d:"M12 17h.01"}]]],"chevron-down":["svg",ns,[["path",{d:"m6 9 6 6 6-6"}]]],"chevron-right":["svg",ns,[["path",{d:"m9 18 6-6-6-6"}]]],"chevron-up":["svg",ns,[["path",{d:"m18 15-6-6-6 6"}]]],menu:["svg",ns,[["line",{x1:"4",x2:"20",y1:"12",y2:"12"}],["line",{x1:"4",x2:"20",y1:"6",y2:"6"}],["line",{x1:"4",x2:"20",y1:"18",y2:"18"}]]],pencil:["svg",ns,[["path",{d:"M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z"}],["path",{d:"m15 5 4 4"}]]],plus:["svg",ns,[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]]],"plus-circle":["svg",ns,[["circle",{cx:"12",cy:"12",r:"10"}],["path",{d:"M8 12h8"}],["path",{d:"M12 8v8"}]]],"trash-2":["svg",ns,[["path",{d:"M3 6h18"}],["path",{d:"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"}],["path",{d:"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"}],["line",{x1:"10",x2:"10",y1:"11",y2:"17"}],["line",{x1:"14",x2:"14",y1:"11",y2:"17"}]]],x:["svg",ns,[["path",{d:"M18 6 6 18"}],["path",{d:"m6 6 12 12"}]]],settings:["svg",ns,[["path",{d:"M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"}],["circle",{cx:"12",cy:"12",r:"3"}]]],"check-circle":["svg",ns,[["path",{d:"M21.801 10A10 10 0 1 1 17 3.335"}],["path",{d:"m9 11 3 3L22 4"}]]],"chevrons-left-right-ellipsis":["svg",ns,[["path",{d:"m18 8 4 4-4 4"}],["path",{d:"m6 8-4 4 4 4"}],["path",{d:"M8 12h.01"}],["path",{d:"M12 12h.01"}],["path",{d:"M16 12h.01"}]]],"message-circle":["svg",ns,[["path",{d:"M7.9 20A9 9 0 1 0 4 16.1L2 22Z"}]]]};class ds extends we{constructor(){super(...arguments),this.size=T}render(){if(!this.icon||!ls[this.icon])return console.error(`invalid icon: '${this.icon}'`),null;const t=(([t,e,i])=>ss(t,e,i))(ls[this.icon]);return t.setAttribute("width",this.size.value),t.setAttribute("height",this.size.value),t}}ds.styles=wt`
    :host {
      display: inline-flex;
    }
  `,rs([ts()],ds.prototype,"size",void 0),rs([ts()],ds.prototype,"icon",void 0),customElements.define("fds-icon",ds);var hs=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};class ps extends we{constructor(){super(),this.label="",this.disabled=!1,this.checked=!1,this.value="on",this._internals=this.attachInternals(),this.addEventListener("click",t=>{var e;if(t.target===this){t.preventDefault(),t.stopPropagation();const i=null===(e=this.shadowRoot)||void 0===e?void 0:e.getElementById("checkbox");i&&i.click()}})}firstUpdated(){this.tabIndex=0,this.setValidity()}render(){return ee`
      <input
        type="checkbox"
        id="checkbox"
        .disabled=${this.disabled}
        .checked="${this.checked}"
        .value="${this.value}"
        @change=${this.handleSelect}
        @click=${t=>{t.stopPropagation()}}
      />
      ${this.label&&ee`<label for="checkbox" class="ui-label-text">${this.label}</label>`}
    `}handleSelect(){this.disabled||(this.checked=!this.checked,this.setValidity(),this.setFormValue(),setTimeout(()=>{this.dispatchEvent(new CustomEvent("select",{detail:this.checked}))}))}checkValidity(){return this._internals.checkValidity()}reportValidity(){return this._internals.reportValidity()}get validity(){return this._internals.validity}get labels(){return this._internals.labels}get validationMessage(){return this._internals.validationMessage}setValidity(){var t;const e=null===(t=this.shadowRoot)||void 0===t?void 0:t.getElementById("checkbox");this._internals.setValidity(e.validity,e.validationMessage,e)}setFormValue(){if(this.checked){void 0!==this.name&&this._internals.setFormValue(this.value.toString())}else this._internals.setFormValue(null)}}ps.formAssociated=!0,ps.shadowRootOptions={...we.shadowRootOptions,delegatesFocus:!0},ps.styles=[Jo,wt`
      :host {
        user-select: none;
      }

      #checkbox {
        appearance: none;
      }

      label {
        padding: 0 16px;
        position: relative;
        right: 7px;
      }

      label,
      #checkbox::before {
        cursor: pointer;
      }

      #checkbox::before {
        content: '';
        height: 16px;
        width: 16px;
        display: inline-block;
        vertical-align: sub;
        border: 2px solid ${Vo};
        border-radius: ${ke};
      }

      #checkbox:checked::before {
        border-color: ${Ko};
        background-image: url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAiIGhlaWdodD0iOCIgdmlld0JveD0iMCAwIDEwIDgiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxwYXRoIGQ9Ik0zLjM4Nzc2IDcuNDAzM0wwLjE0NjA2NiA0LjE2MTYxQy0wLjA0ODY4ODcgMy45NjY4NSAtMC4wNDg2ODg3IDMuNjUxMDggMC4xNDYwNjYgMy40NTYzMUwwLjg1MTM0OSAyLjc1MUMxLjA0NjEgMi41NTYyMyAxLjM2MTkgMi41NTYyMyAxLjU1NjY1IDIuNzUxTDMuNzQwNDEgNC45MzQ3NEw4LjQxNzc4IDAuMjU3Mzk0QzguNjEyNTQgMC4wNjI2Mzk0IDguOTI4MzMgMC4wNjI2Mzk0IDkuMTIzMDggMC4yNTczOTRMOS44MjgzNyAwLjk2MjY5NkMxMC4wMjMxIDEuMTU3NDUgMTAuMDIzMSAxLjQ3MzIyIDkuODI4MzcgMS42NjhMNC4wOTMwNiA3LjQwMzMyQzMuODk4MjkgNy41OTgwOCAzLjU4MjUxIDcuNTk4MDggMy4zODc3NiA3LjQwMzNWNy40MDMzWiIgZmlsbD0id2hpdGUiLz4KPC9zdmc+Cg==');
        background-color: ${Ko};
        background-repeat: no-repeat;
        background-position: center;
      }

      #checkbox:disabled::before,
      #checkbox:disabled + label {
        cursor: default;
        color: ${Qo};
      }

      #checkbox:disabled::before {
        border-color: ${Qo};
      }

      #checkbox:disabled#checkbox:checked::before {
        background-color: ${Qo};
      }
    `],hs([ts()],ps.prototype,"label",void 0),hs([ts({type:Boolean})],ps.prototype,"disabled",void 0),hs([ts({type:Boolean})],ps.prototype,"checked",void 0),hs([ts()],ps.prototype,"value",void 0),hs([ts()],ps.prototype,"name",void 0),customElements.define("fds-checkbox",ps),customElements.define("fds-dropdown",os);const cs={initialize(){g.apply(this);const t=this._getOptionValues();customElements.whenDefined("fds-dropdown").then(()=>{const e=document.createElement("fds-dropdown");e.options=this._optionValuesToFdsDropdownOptions(t),e.value=this._optionValuesToFdsDropdownOptions(t.filter(t=>t.selected)),e.multiple=!0,e.setAttribute("id",this.el[0].id),this.el[0].name&&e.setAttribute("name",this.el[0].name),this.el.replaceWith(e)})},_getOptionValues(){return this.$("option").toArray().map(t=>{if(null===t.textContent)throw new Error("Option element does not have text content");const e=t.textContent.trim();if(""!==e)return{label:e,value:t.value,selected:""===t.getAttribute("selected")}}).filter(t=>void 0!==t)},_optionValuesToFdsDropdownOptions:t=>t.map(t=>({label:t.label,value:t.value}))};ckan.module("digitraffic_core_multi_select",cs);const ms={initialize(){g.apply(this),this._kindSelect().on("change",this._showPersonFields),this._showPersonFields()},_kindSelect(){return this.el.find('select[name="contact_point_type"]')},_showPersonFields(){const t="http://www.w3.org/2006/vcard/ns#Individual"===this._kindSelect().val();this.el.find("[data-person-only]").toggleClass("d-none",!t)}};ckan.module("organization-contact-form",ms);const gs={_organizationId:"",_contactsUrls:{},_loads:0,initialize(){g.apply(this);const t=this.el[0];if(!document.body.contains(t))return;this._organizationId=t.dataset.organizationId??"",this._contactsUrls=JSON.parse(t.dataset.contactsUrls??"{}");const e=this._ownerSelect();0!==e.length&&(this._loadContactsOf(String(e.val()??"")),e.on("change",()=>{this._loadContactsOf(String(e.val()??""))}),document.addEventListener("visibilitychange",()=>{"visible"===document.visibilityState&&this._loadContactsOf(this._organizationId)}))},_ownerSelect:()=>$('select[name="owner_org"]'),async _loadContactsOf(t){const e=this.el[0],i=e.dataset.contactsApi,a=++this._loads;if(t!==this._organizationId){const i=e.querySelector('option[value=""]');e.replaceChildren(...i?[i]:[]),this._organizationId=t,this.el.closest(".form-group").find("[data-organization-contact-none]").addClass("d-none")}if(i&&t&&document.body.contains(e))try{const e=await fetch(`${i}?organization_id=${encodeURIComponent(t)}`,{credentials:"same-origin"}),o=e.ok?await e.json():null;o?.success&&a===this._loads&&this._showContacts(o.result)}catch{}},_showContacts(t){const e=this.el[0],i=e.value,a=e.querySelector('option[value=""]');e.replaceChildren(...a?[a]:[],...t.map(t=>new Option((t=>t.affiliation_title?`${t.fn}, ${t.affiliation_title} <${t.has_email}>`:`${t.fn} <${t.has_email}>`)(t),t.id))),e.value=t.some(t=>t.id===i)?i:"",this._showNoContactsNotice()},_showNoContactsNotice(){const t=this.el.closest(".form-group").find("[data-organization-contact-none]"),e=t.find("[data-organization-contact-manage]"),i=null!==this.el[0].querySelector('option:not([value=""])');t.toggleClass("d-none",i||!this._organizationId);const a=this._contactsUrls[this._organizationId];e.toggleClass("d-none",!a),e.attr("href",a??"#")}};ckan.module("organization-contact-select",gs);const ys={START_TIMESTAMP_TZ_CSS_QUERY:"#field-start_timestamp-tz",END_TIMESTAMP_TZ_CSS_QUERY:"#field-end_timestamp-tz",initialize(){g.apply(this);const t=this._getStartTimestampTZ(),e=this._getEndTimestampTZ();this._moveToEnd(t),t.find(this.START_TIMESTAMP_TZ_CSS_QUERY).on("change",t=>{const i=t.target.value;e.find(this.END_TIMESTAMP_TZ_CSS_QUERY).val(i)}),e.hide(),this._showNecessityLabels()},_getStartTimestampTZ(){return this.$(".datetime-row").find(".datetime-field").has(this.START_TIMESTAMP_TZ_CSS_QUERY)},_getEndTimestampTZ(){return this.$(".datetime-row").find(".datetime-field").has(this.END_TIMESTAMP_TZ_CSS_QUERY)},_moveToEnd(t){t.appendTo(this.el)},_showNecessityLabels(){const t=this.$(".hide-necessity");t.length&&t.removeClass("hide-necessity")}};ckan.module("digitraffic_core_temporal_coverage",ys);
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
const us=1;let fs=class{constructor(t){}get _$AU(){return this._$AM._$AU}_$AT(t,e,i){this._$Ct=t,this._$AM=e,this._$Ci=i}_$AS(t,e){return this.update(t,e)}update(t,e){return this.render(...e)}};
/**
   * @license
   * Copyright 2018 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */const bs="important",vs=" !"+bs,_s=(t=>(...e)=>({_$litDirective$:t,values:e}))(class extends fs{constructor(t){var e;if(super(t),t.type!==us||"style"!==t.name||(null===(e=t.strings)||void 0===e?void 0:e.length)>2)throw Error("The `styleMap` directive must be used in the `style` attribute and must be the only part in the attribute.")}render(t){return Object.keys(t).reduce((e,i)=>{const a=t[i];return null==a?e:e+`${i=i.includes("-")?i:i.replace(/(?:^(webkit|moz|ms|o)|)(?=[A-Z])/g,"-$&").toLowerCase()}:${a};`},"")}update(t,[e]){const{style:i}=t.element;if(void 0===this.ht){this.ht=new Set;for(const t in e)this.ht.add(t);return this.render(e)}this.ht.forEach(t=>{null==e[t]&&(this.ht.delete(t),t.includes("-")?i.removeProperty(t):i[t]="")});for(const t in e){const a=e[t];if(null!=a){this.ht.add(t);const e="string"==typeof a&&a.endsWith(vs);t.includes("-")||e?i.setProperty(t,e?a.slice(0,-11):a,e?bs:""):i[t]=a}}return ie}});var ws,$s,ks=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};!function(t){t.primary="primary",t.secondary="secondary"}(ws||(ws={})),function(t){t.left="left",t.right="right"}($s||($s={}));class xs extends we{constructor(){super(...arguments),this.variant=ws.primary,this.items=[],this.verticalMenuNavText="",this.verticalMenuThreshold=768,this._open=!1}connectedCallback(){super.connectedCallback(),$t(this.shadowRoot,[xs.cssVariables,Jo,xs.collapsedNavigationStyles,this.desktopStyles()])}render(){const t=this.items.filter(t=>t.position===$s.right),e=this.items.filter(t=>t.position!==$s.right);return ee` <div class="navigation-wrapper">
      <div class="navigation navigation--${this.variant} ui-label-text">
        ${this.variant===ws.primary?ee` <div class="navigation__header">
              <slot></slot>
            </div>`:ae}
        <ul class="navigation__body ${this._open?"navigation__open":""}">
          ${e.map(t=>this.renderItem(t)).concat(t.map((t,e)=>this.renderItem(t,0===e?"item__first-right":"")))}
        </ul>
        <div class="navigation__button-wrapper">${this.renderNavigationButton()}</div>
      </div>
    </div>`}renderNavigationButton(){let t;switch(this.variant){case ws.primary:t=this._open?ee`<fds-icon icon="chevron-up"></fds-icon>`:ee`<fds-icon icon="chevron-down"></fds-icon>`;break;case ws.secondary:t=ee`<fds-icon icon="menu"></fds-icon>`}return ee`
      <button
        class="navigation__button navigation__button--${this.variant}"
        type="button"
        @click=${this.handleNavigationClick}
      >
        <span class="navigation__label ui-label-text">${this.verticalMenuNavText}</span>
        ${t}
      </button>
    `}handleNavigationClick(){this._open=!this._open}renderItem(t,e=""){var i;const a=null!==(i=t.verticalMenuOrder)&&void 0!==i?i:0;return ee` <li
      @click=${()=>this.handleSelect(t)}
      class="item ${this.selected===t?"item--active":""} ${e}"
      style=${_s({order:a})}
    >
      <div class="item__label">
        ${t.icon&&ee`<fds-icon class="item__icon" .icon="${t.icon}"></fds-icon>`}
        <span>${t.label}</span>
      </div>
    </li>`}handleSelect(t){this.selected=t,this.dispatchEvent(new CustomEvent("select",{detail:t}))}desktopStyles(){return wt`
      @container navigation-wrapper (min-width: ${_t(this.verticalMenuThreshold)}px) {
        .navigation {
          flex-wrap: nowrap;
        }

        .navigation__body {
          width: 100%;
          order: 0;
          align-items: end;
          flex-direction: row;

          height: auto;
          visibility: visible;
          opacity: 1;
          overflow-y: visible;
          margin-left: 0;
          margin-top: 0;
        }

        .item__first-right {
          margin-left: auto;
        }

        .item {
          justify-items: center;
          order: 0 !important;
        }

        .item--active {
          padding-right: var(--element-horizontal-padding--primary);
        }

        .navigation--primary {
          height: 40px;
        }

        .navigation--primary .item--active:after {
          content: '';
          position: relative;
          top: 1px;
          border-left: 6px solid transparent;
          border-right: 6px solid transparent;
          border-bottom: var(--element-vertical-padding--primary) solid ${Fo};
        }

        /* Disable the arrow shown on collapsed view */
        .navigation--primary .navigation__open .item--active .item__label:after {
          content: '';
          display: none;
        }

        .navigation--secondary .item {
          padding-bottom: calc(
            var(--element-vertical-padding--secondary) - var(--item-border-bottom-width--secondary)
          );
          border-bottom: var(--item-border-bottom-width--secondary) solid white;
        }

        .navigation--secondary .item--active {
          border-bottom: var(--item-border-bottom-width--secondary) solid black;
        }

        .navigation__button {
          display: none;
        }

        li:not(:has(ul)) {
          padding: 0;
          border-bottom: none;
          width: auto;
        }
      }
    `}}xs.cssVariables=wt`
    :host {
      --element-vertical-padding--primary: 9px;
      --element-vertical-padding--secondary: 16px;
      --element-horizontal-padding--primary: 20px;
      --item-border-bottom-width--secondary: 3px;
    }
  `,xs.collapsedNavigationStyles=wt`
    .navigation-wrapper {
      container-type: inline-size;
      container-name: navigation-wrapper;
    }
    .navigation {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      width: 100%;
      user-select: none;
    }

    .navigation__header,
    .navigation__body,
    .item__label {
      display: flex;
    }

    .item {
      cursor: pointer;
      display: grid;
      grid-template-rows: auto 0;
      padding: var(--element-vertical-padding--primary) var(--element-horizontal-padding--primary);
    }

    .item--active {
      padding-right: 0;
    }

    .navigation--secondary .item {
      padding: var(--element-vertical-padding--secondary) 16px;
    }

    .item__label {
      align-items: end;
    }

    .item__icon {
      margin-right: 6px;
    }

    .navigation__header ::slotted(*) {
      padding: var(--element-vertical-padding--primary) 24px var(--element-vertical-padding--primary) 32px;
    }

    .navigation__body {
      order: 2;
      align-items: stretch;
      flex-direction: column;
      list-style: none;
      margin: 0;
      padding: 0;

      height: 1px;
      width: 1px;
      visibility: hidden;
      opacity: 0;
      overflow-y: hidden;
      margin-left: -1px;
      margin-top: -1px;
      white-space: nowrap;
    }

    .navigation--primary {
      background-color: ${Vo};
      color: ${Fo};
    }

    .navigation--primary .item:hover {
      color: ${Qo};
    }

    .navigation--primary .navigation__open .item--active .item__label:after {
      content: '';
      position: relative;
      align-self: center;
      height: 0;
      margin-left: auto;
      border-top: 6px solid transparent;
      border-bottom: 6px solid transparent;
      border-right: var(--element-vertical-padding--primary) solid ${Fo};
    }

    .navigation--secondary {
      background-color: ${Fo};
      border-bottom: 1px solid ${Vo};
    }

    .navigation--secondary .item {
      border-bottom: 1px solid ${Go};
    }

    .navigation--secondary .item:hover {
      color: ${Qo};
    }

    .navigation__open {
      height: auto;
      width: 100%;
      visibility: visible;
      opacity: 1;
      overflow-y: visible;
      margin-left: 0;
      margin-top: 0;

      border-top: 1px solid ${Go};
    }

    .navigation__button-wrapper {
      flex-grow: 1;
      display: flex;
      justify-content: flex-end;
    }

    .navigation__button {
      display: flex;
      align-items: center;

      border: none;
      border-radius: 4px;
      cursor: pointer;
      font-weight: 600;
      text-align: center;
      user-select: none;
      white-space: nowrap;
    }

    .navigation__button--primary {
      background-color: ${Vo};
      color: ${Fo};
      padding: var(--element-vertical-padding--primary);
    }

    .navigation__button--primary:hover {
      color: ${Qo};
    }

    .navigation__button--secondary {
      background-color: ${Fo};
      color: ${Vo};
      padding: var(--element-vertical-padding--secondary);
    }

    .navigation__button--secondary:hover {
      color: ${Qo};
    }

    .navigation__label {
      margin-right: 10px;
    }
  `,xs.styles=[xs.cssVariables,Jo,xs.collapsedNavigationStyles],ks([ts()],xs.prototype,"variant",void 0),ks([ts()],xs.prototype,"items",void 0),ks([ts()],xs.prototype,"selected",void 0),ks([ts({attribute:"vertical-menu-nav-text"})],xs.prototype,"verticalMenuNavText",void 0),ks([ts({type:Number,attribute:"vertical-menu-threshold"})],xs.prototype,"verticalMenuThreshold",void 0),ks([function(t){return ts({...t,state:!0})}()],xs.prototype,"_open",void 0),customElements.define("fds-navigation",xs);const Ss={initialize:function(){const t={label:"Digitraffic",value:"digitraffic",url:"https://www.digitraffic.fi/"},e=[{label:"Liikennetilanne",value:"liikennetilanne",url:"https://liikennetilanne.fintraffic.fi/"},{label:"Palauteväylä",value:"palautevayla",url:"https://www.palautevayla.fi/aspa?lang=fi"},{label:"Junalähdöt",value:"junalahdot",url:"https://junalahdot.fintraffic.fi/"},{label:"Fintraffic Mobiili",value:"fintraffic-mobiili",url:"https://www.fintraffic.fi/fi/mobiili"},{label:"Fintraffic Matka",value:"fintraffic-matka",url:"https://matka.fintraffic.fi/"},{label:"Fintraffic Sky",value:"fintraffic-sky",url:"https://sky.fintraffic.fi/"},t,{label:"Digitransit",value:"digitransit",url:"https://digitransit.fi/"},{label:"NAP",value:"nap",url:"https://finap.fi/#/"}];customElements.whenDefined("fds-navigation").then(()=>{const i=document.createElement("fds-navigation");i.setAttribute("vertical-menu-threshold","1225"),i.innerHTML='\n      <a href="https://www.fintraffic.fi/fi">\n              <svg viewBox="0 0 253 42" style="height: 18px">\n                  <use href="/assets/fintraffic_horizontal_white.svg#fintraffic_horizontal_white"></use>\n              </svg>\n          </a>';i.variant=ws.primary,i.items=e,i.selected=t,i.verticalMenuNavText="Services",i.addEventListener("select",e=>{const i=e.detail;window.open(i.url,"_blank"),e.target instanceof xs&&(e.target.selected=t)}),this.el.replaceWith(i)})}};ckan.module("digitraffic_core_top_navigation",Ss);const Es={...y(),_getMenuController:()=>$("#user-action-select"),_getMenu:()=>$("#user-action-list")};ckan.module("digitraffic_core_user_actions",Es),document.addEventListener("shown.bs.popover",function(t){if(!t?.target)return void console.warn("Popover shown event has no target");const e=t.target.getAttribute("aria-describedby"),a=document.getElementById(e),o=i.Popover.getInstance(a);$(a).find(".popover-close-button").on("click",()=>{o?.hide()})}),jQuery(function(){$(".js-disabled").removeClass("js-disabled"),m({icons:{ExternalLink:d,User:c,Menu:p,Globe:h,ChevronDown:r,ChevronUp:l}})})}(bootstrap);
