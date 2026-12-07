!function(t){"use strict";function e(t){var e=Object.create(null);return t&&Object.keys(t).forEach(function(i){if("default"!==i){var a=Object.getOwnPropertyDescriptor(t,i);Object.defineProperty(e,i,a.get?a:{enumerable:!0,get:function(){return t[i]}})}}),e.default=t,Object.freeze(e)}var i=e(t);
/**
   * @license lucide v1.14.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */const a={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"},o=([t,e,i])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",t);return Object.keys(e).forEach(t=>{a.setAttribute(t,String(e[t]))}),i?.length&&i.forEach(t=>{const e=o(t);a.appendChild(e)}),a},s=t=>"string"==typeof t?t:t&&t.class?t.class&&"string"==typeof t.class?t.class.split(" "):t.class&&Array.isArray(t.class)?t.class:"":"",n=(t,{nameAttr:e,icons:i,attrs:n})=>{const r=t.getAttribute(e);if(null==r)return;const l=i[(t=>{const e=(t=>t.replace(/^([A-Z])|[\s-_]+(\w)/g,(t,e,i)=>i?i.toUpperCase():e.toLowerCase()))(t);return e.charAt(0).toUpperCase()+e.slice(1)})(r)];if(!l)return console.warn(`${t.outerHTML} icon name was not found in the provided icons object.`);const d=(t=>Array.from(t.attributes).reduce((t,e)=>(t[e.name]=e.value,t),{}))(t),h=(t=>{for(const e in t)if(e.startsWith("aria-")||"role"===e||"title"===e)return!0;return!1})(d)?{}:{"aria-hidden":"true"},p={...a,"data-lucide":r,...h,...n,...d},c=((...t)=>t.filter((t,e,i)=>Boolean(t)&&""!==t.trim()&&i.indexOf(t)===e).join(" ").trim())("lucide",`lucide-${r}`,...s(d),...s(n));c&&Object.assign(p,{class:c});const m=((t,e={})=>{const i={...a,...e};return o(["svg",i,t])})(l,p);return t.parentNode?.replaceChild(m,t)},r=[["path",{d:"m6 9 6 6 6-6"}]],l=[["path",{d:"m18 15-6-6-6 6"}]],d=[["path",{d:"M15 3h6v6"}],["path",{d:"M10 14 21 3"}],["path",{d:"M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"}]],h=[["circle",{cx:"12",cy:"12",r:"10"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"}],["path",{d:"M2 12h20"}]],p=[["path",{d:"m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"}],["rect",{x:"2",y:"4",width:"20",height:"16",rx:"2"}]],c=[["path",{d:"M4 5h16"}],["path",{d:"M4 12h16"}],["path",{d:"M4 19h16"}]],m=[["path",{d:"M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"}],["circle",{cx:"12",cy:"7",r:"4"}]],g=({icons:t={},nameAttr:e="data-lucide",attrs:i={},root:a=document,inTemplates:o}={})=>{if(!Object.values(t).length)throw new Error("Please provide an icons object.\nIf you want to use all the icons you can import it like:\n `import { createIcons, icons } from 'lucide';\nlucide.createIcons({icons});`");if(void 0===a)throw new Error("`createIcons()` only works in a browser environment.");if(Array.from(a.querySelectorAll(`[${e}]`)).forEach(a=>n(a,{nameAttr:e,icons:t,attrs:i})),o){Array.from(a.querySelectorAll("template")).forEach(a=>g({icons:t,nameAttr:e,attrs:i,root:a.content,inTemplates:o}))}if("data-lucide"===e){const e=a.querySelectorAll("[icon-name]");e.length>0&&(console.warn("[Lucide] Some icons were found with the now deprecated icon-name attribute. These will still be replaced for backwards compatibility, but will no longer be supported in v1.0 and you should switch to data-lucide"),Array.from(e).forEach(e=>n(e,{nameAttr:"icon-name",icons:t,attrs:i})))}};
/**
   * @license lucide v1.14.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */function y(){$.proxyAll(this,/^_/)}const u=()=>({initialize(){y.apply(this),this._getMenuController().on("click",this._onMenuControllerClick),this._getMenuController().on("keydown",this._onMenuControllerKeyDown),this._getMenu().on("keydown",this._onMenuKeyDown)},_onMenuControllerClick(t){this._getMenuController().has(t.target)&&this._toggleList()},_onMenuControllerKeyDown(t){if(this._getMenuController().has(t.target)){const{key:e}=t;switch(e){case" ":case"Enter":t.preventDefault(),this._toggleList();break;case"ArrowDown":t.preventDefault(),this._focus("first")}}},_onMenuKeyDown(t){if(this._getMenuController().is(":visible")&&this._getMenu().has(t.target)){const{key:e}=t;switch(e){case"Escape":t.preventDefault(),this._closeList(),this._focus("menuController");break;case"ArrowDown":$(t.target).is("select")||(t.preventDefault(),this._focus("next"));break;case"ArrowUp":$(t.target).is("select")||(t.preventDefault(),this._focus("previous"))}}},_expandedClass:"expanded",_focus(t){let e;const i=this.el.find(":focus")[0],a=!!i&&!!this._getMenu().has(i),o=a&&this._getMenu().find("a:last")[0]===i,s=a&&this._getMenu().find("a:first")[0]===i;switch(t){case"first":e=this._getMenu().find("a:first");break;case"menuController":e=this._getMenuController();break;case"next":if(a){if(o)return;{const t=this._getMenu().find("a");e=t.filter(e=>e>0&&t[e-1]===i)}}else e=this._getMenu().find("a:first");break;case"previous":if(a){if(s)return;{const t=this._getMenu().find("a");e=t.filter(e=>e<t.length-1&&t[e+1]===i)}}else e=this._getMenu().find("a:first")}e.trigger("focus")},_toggleList(){this._isMenuOpen()?(this._closeList(),this._focus("menuController")):(this._openList(),this._focus("first"))},_isMenuOpen(){return this._getMenu().hasClass(this._expandedClass)},_closeList(){const t=this._getMenuController();this._getMenu().removeClass(this._expandedClass),t.attr("aria-expanded","false")},_openList(){const t=this._getMenuController();this._getMenu().addClass(this._expandedClass),t.attr("aria-expanded","true")},_getMenuController(){throw Error("No controller")},_getMenu(){throw Error("No menu")}}),f={...u(),_getMenuController:()=>$("#app-nav-hamburger-button"),_getMenu:()=>$("#nav-interactions-wrapper")};ckan.module("digitraffic_core_app_navigation",f);const b={"https://w3id.org/mobilitydcat-ap/mobility-theme/air-and-space-travel":[],"https://w3id.org/mobilitydcat-ap/mobility-theme/cycle-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/network-closures-diversions","https://w3id.org/mobilitydcat-ap/mobility-theme/network-detailed-attributes","https://w3id.org/mobilitydcat-ap/mobility-theme/network-geometry-and-lane-character"],"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-traffic-signs-and-regulations":["https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/direction-of-travel-on-reversible-lanes","https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-overtaking-bans-on-heavy-goods-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-speed-limits","https://w3id.org/mobilitydcat-ap/mobility-theme/lane-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/other-access-restrictions-and-traffic-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/other-temporary-traffic-management-measures-or-plans","https://w3id.org/mobilitydcat-ap/mobility-theme/road-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-closures-and-access-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/filling-and-charging-stations":["https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-charging-points-for-electric-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-filling-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-charging-points","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-filling-stations"],"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-and-logistics":["https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-delivery-areas","https://w3id.org/mobilitydcat-ap/mobility-theme/freight-delivery-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-delivery-areas"],"https://w3id.org/mobilitydcat-ap/mobility-theme/general-information-for-trip-planning-":["https://w3id.org/mobilitydcat-ap/mobility-theme/address-identifiers","https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-costs","https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-environmental-factors","https://w3id.org/mobilitydcat-ap/mobility-theme/points-of-interest","https://w3id.org/mobilitydcat-ap/mobility-theme/topographic-places"],"https://w3id.org/mobilitydcat-ap/mobility-theme/other":[],"https://w3id.org/mobilitydcat-ap/mobility-theme/parking-service-and-rest-area-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/bike-parking-locations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-locations-and-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/park-and-ride-stops","https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-locations-and-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-locations-and-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-accessibility-facilities","https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-geometry"],"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-non-scheduled-transport":["https://w3id.org/mobilitydcat-ap/mobility-theme/accesibility-information-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/fares","https://w3id.org/mobilitydcat-ap/mobility-theme/locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/provider-data","https://w3id.org/mobilitydcat-ap/mobility-theme/reservation-and-purchase-options","https://w3id.org/mobilitydcat-ap/mobility-theme/service-areas-and-service-times"],"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-scheduled-transport":["https://w3id.org/mobilitydcat-ap/mobility-theme/basic-commercial-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/basic-common-standard-fares","https://w3id.org/mobilitydcat-ap/mobility-theme/common-fare-products","https://w3id.org/mobilitydcat-ap/mobility-theme/connection-links","https://w3id.org/mobilitydcat-ap/mobility-theme/disruptions-delays-cancellations","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/hours-of-operation","https://w3id.org/mobilitydcat-ap/mobility-theme/network-topology-and-routes-lines","https://w3id.org/mobilitydcat-ap/mobility-theme/operational-calendar","https://w3id.org/mobilitydcat-ap/mobility-theme/passenger-classes","https://w3id.org/mobilitydcat-ap/mobility-theme/planned-interchanges-between-scheduled-services","https://w3id.org/mobilitydcat-ap/mobility-theme/purchase-information","https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-estimated-departure-and-arrival-times","https://w3id.org/mobilitydcat-ap/mobility-theme/special-fare-products","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-accessibility-and-paths-within-facility","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-geometry-and-map-layout","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-location-and-features","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-status-of-features","https://w3id.org/mobilitydcat-ap/mobility-theme/timetables-static","https://w3id.org/mobilitydcat-ap/mobility-theme/transport-operators","https://w3id.org/mobilitydcat-ap/mobility-theme/vehicle-details"],"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/current-travel-times","https://w3id.org/mobilitydcat-ap/mobility-theme/expected-delays","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-length-of-queues","https://w3id.org/mobilitydcat-ap/mobility-theme/predicted-travel-times","https://w3id.org/mobilitydcat-ap/mobility-theme/speed","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-data-at-border-crossings-to-third-countries","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-volume","https://w3id.org/mobilitydcat-ap/mobility-theme/waiting-time-at-border-crossings-to-non-eu-member-states"],"https://w3id.org/mobilitydcat-ap/mobility-theme/road-events-and-conditions":["https://w3id.org/mobilitydcat-ap/mobility-theme/accidents-and-incidents","https://w3id.org/mobilitydcat-ap/mobility-theme/poor-road-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/road-weather-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/road-work-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/long-term-road-works","https://w3id.org/mobilitydcat-ap/mobility-theme/short-term-road-works"],"https://w3id.org/mobilitydcat-ap/mobility-theme/sharing-and-hiring-services":["https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods"],"https://w3id.org/mobilitydcat-ap/mobility-theme/static-road-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/geometry","https://w3id.org/mobilitydcat-ap/mobility-theme/gradients","https://w3id.org/mobilitydcat-ap/mobility-theme/junctions","https://w3id.org/mobilitydcat-ap/mobility-theme/number-of-lanes","https://w3id.org/mobilitydcat-ap/mobility-theme/road-classification","https://w3id.org/mobilitydcat-ap/mobility-theme/road-width"],"https://w3id.org/mobilitydcat-ap/mobility-theme/static-traffic-signs-and-regulations":["https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/other-static-traffic-signs","https://w3id.org/mobilitydcat-ap/mobility-theme/other-traffic-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/permanent-access-restrictions","https://w3id.org/mobilitydcat-ap/mobility-theme/speed-limits","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-circulation-plans","https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-access-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/toll-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/applicable-road-user-charges-and-payment-methods","https://w3id.org/mobilitydcat-ap/mobility-theme/identification-of-tolled-roads","https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-tolling-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods-for-tolls"],"https://w3id.org/mobilitydcat-ap/mobility-theme/waterways-and-water-bodies":[]},v=new Set(Object.keys(b)),_=new Set(Object.values(b).flat()),w={"https://w3id.org/mobilitydcat-ap/mobility-theme/accesibility-information-for-vehicles":{en:"Accesibility information for vehicles",fi:"Ajoneuvojen esteettömyystiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/accidents-and-incidents":{en:"Accidents and incidents",fi:"Liikenneonnettomuudet ja -häiriöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/address-identifiers":{en:"Address identifiers",fi:"Osoitetunnisteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/air-and-space-travel":{en:"Air and space travel",fi:"Ilma- ja avaruusmatkailu"},"https://w3id.org/mobilitydcat-ap/mobility-theme/applicable-road-user-charges-and-payment-methods":{en:"Applicable road user charges and payment methods",fi:"Sovellettavat tienkäyttömaksut ja maksutavat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-charging-points-for-electric-vehicles":{en:"Availability of charging points for electric vehicles",fi:"Sähköajoneuvojen latauspisteiden saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-delivery-areas":{en:"Availability of delivery areas",fi:"Lastaus- ja purkauspaikkojen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-filling-stations":{en:"Availability of filling stations",fi:"Tankkausasemien saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/basic-commercial-conditions":{en:"Basic commercial conditions",fi:"Kaupalliset perusehdot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/basic-common-standard-fares":{en:"Basic common standard fares",fi:"Yleiset perusmaksut"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-availability":{en:"Bike-hiring Availability",fi:"Vuokrapyörien saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-stations":{en:"Bike-hiring Stations",fi:"Pyöränvuokrausasemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-parking-locations":{en:"Bike-parking locations",fi:"Polkupyöräparkit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-availability":{en:"Bike sharing Availability",fi:"Kaupunkipyörien saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-locations-and-stations":{en:"Bike-sharing Locations and stations",fi:"Kaupunkipyörien sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-access-conditions":{en:"Bridge access conditions",fi:"Siltojen käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-closures-and-access-conditions":{en:"Bridge closures and access conditions",fi:"Siltojen sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-availability":{en:"Car-hiring Availability",fi:"Autonvuokrauksen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-stations":{en:"Car-hiring Stations",fi:"Autonvuokrausasemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-availability":{en:"Car parking availability",fi:"Autojen pysäköinnin saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-locations-and-conditions":{en:"Car parking locations and conditions",fi:"Autojen pysäköintipaikat ja -olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-availability":{en:"Car-sharing Availability",fi:"Yhteiskäyttöautojen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-locations-and-stations":{en:"Car-sharing Locations and stations",fi:"Yhteiskäyttöautojen sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/common-fare-products":{en:"Common fare products",fi:"Yleiset lipputuotteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/connection-links":{en:"Connection links",fi:"Vaihtoyhteydet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/current-travel-times":{en:"Current travel times",fi:"Ajankohtaiset matka-ajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/cycle-network-data":{en:"Cycle network data",fi:"Pyöräilyverkon tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/direction-of-travel-on-reversible-lanes":{en:"Direction of travel on reversible lanes",fi:"Vaihtuvasuuntaisten kaistojen ajosuunta"},"https://w3id.org/mobilitydcat-ap/mobility-theme/disruptions-delays-cancellations":{en:"Disruptions, delays, cancellations",fi:"Häiriöt, viivästykset, peruutukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-overtaking-bans-on-heavy-goods-vehicles":{en:"Dynamic overtaking bans on heavy goods vehicles",fi:"Dynaamiset raskaiden ajoneuvojen ohituskiellot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-speed-limits":{en:"Dynamic speed limits",fi:"Dynaamiset nopeusrajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-traffic-signs-and-regulations":{en:"Dynamic traffic signs and regulations",fi:"Dynaamiset liikennemerkit ja -säännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-availability":{en:"E-scooter-sharing Availability",fi:"Yhteiskäyttöisten sähköpotkulautojen saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-locations-and-stations":{en:"E-scooter-sharing Locations and stations",fi:"Yhteiskäyttöisten sähköpotkulautojen sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles":{en:"Environmental standards for vehicles",fi:"Ajoneuvojen ympäristöstandardit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/expected-delays":{en:"Expected delays",fi:"Tiedossa olevat viivästykset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/fares":{en:"Fares",fi:"Maksut ja tariffit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/filling-and-charging-stations":{en:"Filling and charging stations",fi:"Tankkaus- ja latausasemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-and-logistics":{en:"Freight and logistics",fi:"Rahti ja logistiikka"},"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-delivery-regulations":{en:"Freight delivery regulations",fi:"Rahdinkuljetusmääräykset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/general-information-for-trip-planning-":{en:"General information for trip-planning",fi:"Yleistä tietoa reittisuunnitteluun"},"https://w3id.org/mobilitydcat-ap/mobility-theme/geometry":{en:"Geometry",fi:"Geometria"},"https://w3id.org/mobilitydcat-ap/mobility-theme/gradients":{en:"Gradients",fi:"Kaltevuudet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/hours-of-operation":{en:"Hours of operation",fi:"Käyttöajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/identification-of-tolled-roads":{en:"Identification of tolled roads",fi:"Tietullin alaisten teiden yksilöiminen"},"https://w3id.org/mobilitydcat-ap/mobility-theme/junctions":{en:"Junctions",fi:"Liittymät"},"https://w3id.org/mobilitydcat-ap/mobility-theme/lane-closures-and-access-conditions":{en:"Lane closures and access conditions",fi:"Kaistojen sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-charging-points":{en:"Location and conditions of charging points",fi:"Latauspisteiden sijainnit ja olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-filling-stations":{en:"Location and conditions of filling stations",fi:"Tankkausasemien sijainnit ja olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-length-of-queues":{en:"Location and length of queues",fi:"Jonojen sijainti ja pituus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-delivery-areas":{en:"Location of delivery areas",fi:"Lastaus- ja purkausalueiden sijainti"},"https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-tolling-stations":{en:"Location of tolling stations",fi:"Tietulliasemien sijainti"},"https://w3id.org/mobilitydcat-ap/mobility-theme/locations-and-stations":{en:"Locations and stations",fi:"Sijainnit ja asemat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/long-term-road-works":{en:"Long-term road works",fi:"Pitkäaikaiset tietyöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-closures-diversions":{en:"Network closures/diversions",fi:"Verkon suljetut osat ja/tai kiertotiet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-detailed-attributes":{en:"Network detailed attributes",fi:"Verkon yksityiskohtaiset tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-geometry-and-lane-character":{en:"Network geometry and lane character",fi:"Verkkogeometria ja kaistojen luonne"},"https://w3id.org/mobilitydcat-ap/mobility-theme/network-topology-and-routes-lines":{en:"Network topology and routes/lines",fi:"Verkkotopologia ja reitit/linjat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/number-of-lanes":{en:"Number of lanes",fi:"Kaistojen määrä"},"https://w3id.org/mobilitydcat-ap/mobility-theme/operational-calendar":{en:"Operational Calendar",fi:"Operatiivinen kalenteri"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other":{en:"Other",fi:"Muu"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-access-restrictions-and-traffic-regulations":{en:"Other access restrictions and traffic regulations",fi:"Muut käyttörajoitukset ja liikennesäännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-static-traffic-signs":{en:"Other static traffic signs",fi:"Muut staattiset liikennemerkit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-temporary-traffic-management-measures-or-plans":{en:"Other temporary traffic management measures or plans",fi:"Muut tilapäiset liikenteenhallintatoimenpiteet tai -suunnitelmat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/other-traffic-regulations":{en:"Other traffic regulations",fi:"Muut liikennesäännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-costs":{en:"Parameters needed to calculate costs",fi:"Kustannusten laskemiseen tarvittavat parametrit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-environmental-factors":{en:"Parameters needed to calculate environmental factors",fi:"Ympäristötekijöiden laskemiseen tarvittavat parametrit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/park-and-ride-stops":{en:"Park and Ride stops",fi:"Julkisen liikenteen liityntäpysäköinti"},"https://w3id.org/mobilitydcat-ap/mobility-theme/parking-service-and-rest-area-information":{en:"Parking, service and rest area information",fi:"Pysäköinti-, palvelu- ja levähdysalueiden tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/passenger-classes":{en:"Passenger classes",fi:"Matkustajaluokat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods":{en:"Payment methods",fi:"Maksutavat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods-for-tolls":{en:"Payment methods for tolls",fi:"Tietullien maksutavat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-accessibility-facilities":{en:"Pedestrian accessibility facilities",fi:"Jalankulkijoiden esteettömyyttä tukevat välineet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-data":{en:"Pedestrian network data",fi:"Jalankulkuverkon tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-geometry":{en:"Pedestrian network geometry",fi:"Jalankulkuverkon geometria"},"https://w3id.org/mobilitydcat-ap/mobility-theme/permanent-access-restrictions":{en:"Permanent access restrictions",fi:"Pysyvät käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/planned-interchanges-between-scheduled-services":{en:"Planned interchanges between scheduled services",fi:"Suunnitellut vaihdot säännöllisten palvelujen välillä"},"https://w3id.org/mobilitydcat-ap/mobility-theme/points-of-interest":{en:"Points of interest",fi:"Kohdepisteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/poor-road-conditions":{en:"Poor road conditions",fi:"Huonokuntoiset tiet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/predicted-travel-times":{en:"Predicted travel times",fi:"Ennustetut matka-ajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/provider-data":{en:"Provider data",fi:"Palveluntarjoajan tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-non-scheduled-transport":{en:"Public transport non-scheduled transport",fi:"Joukkoliikenne, aikatauluttamaton"},"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-scheduled-transport":{en:"Public transport scheduled transport",fi:"Joukkoliikenne, säännöllinen"},"https://w3id.org/mobilitydcat-ap/mobility-theme/purchase-information":{en:"Purchase information",fi:"Ostotiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-estimated-departure-and-arrival-times":{en:"Real-time estimated departure and arrival times",fi:"Reaaliaikaiset arvioidut lähtö- ja saapumisajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data":{en:"Real-time traffic data",fi:"Reaaliaikaiset liikennetiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/reservation-and-purchase-options":{en:"Reservation and purchase options",fi:"Varaus- ja ostovaihtoehdot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-classification":{en:"Road classification",fi:"Tien luokitus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-closures-and-access-conditions":{en:"Road closures and access conditions",fi:"Teiden sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-events-and-conditions":{en:"Road events and conditions",fi:"Tieolosuhteet ja tapahtumat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-weather-conditions":{en:"Road weather conditions",fi:"Tieolosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-width":{en:"Road width",fi:"Teiden leveys"},"https://w3id.org/mobilitydcat-ap/mobility-theme/road-work-information":{en:"Road work information",fi:"Tietyötiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-availability":{en:"Service and rest area availability",fi:"Palvelu- ja levähdysalueiden saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-locations-and-conditions":{en:"Service and rest area locations and conditions",fi:"Palvelu- ja levähdysalueiden sijainnit ja olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/service-areas-and-service-times":{en:"Service areas and service times",fi:"Palvelualueet ja palveluajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/sharing-and-hiring-services":{en:"Sharing and Hiring Services",fi:"Vuokraus- ja yhteiskäyttöpalvelut"},"https://w3id.org/mobilitydcat-ap/mobility-theme/short-term-road-works":{en:"Short-term road works",fi:"Lyhytaikaiset tietyöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/special-fare-products":{en:"Special Fare Products",fi:"Erikoismaksutuotteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/speed":{en:"Speed",fi:"Nopeus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/speed-limits":{en:"Speed limits",fi:"Nopeusrajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/static-road-network-data":{en:"Static road network data",fi:"Staattiset tieverkon tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/static-traffic-signs-and-regulations":{en:"Static traffic signs and regulations",fi:"Staattiset liikennemerkit ja -säännöt"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-accessibility-and-paths-within-facility":{en:"Stop facilities accessibility and paths within facility",fi:"Pysäkkipalveluiden esteettömyys ja reitit"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-geometry-and-map-layout":{en:"Stop facilities geometry and map layout",fi:"Pysäkkipalveluiden geometria ja kartta"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-location-and-features":{en:"Stop facilities location and features",fi:"Pysäkkipalveluiden sijainti ja ominaisuudet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-status-of-features":{en:"Stop facilities status of features",fi:"Pysäkkipalveluiden ominaisuuksien tila"},"https://w3id.org/mobilitydcat-ap/mobility-theme/timetables-static":{en:"Timetables static",fi:"Aikataulut, staattiset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/toll-information":{en:"Toll information",fi:"Tietullitiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/topographic-places":{en:"Topographic places",fi:"Topografiset paikat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-circulation-plans":{en:"Traffic circulation plans",fi:"Liikennevirtasuunnitelmat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-data-at-border-crossings-to-third-countries":{en:"Traffic data at border crossings to third countries",fi:"Liikennetiedot rajanylityspaikoilla kolmansiin maihin"},"https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-volume":{en:"Traffic volume",fi:"Liikenteen määrä"},"https://w3id.org/mobilitydcat-ap/mobility-theme/transport-operators":{en:"Transport operators",fi:"Liikenteenharjoittajat"},"https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-availability":{en:"Truck parking availability",fi:"Kuorma-autopysäköinnin saatavuus"},"https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-locations-and-conditions":{en:"Truck parking locations and conditions",fi:"Kuorma-autojen pysäköintipaikat ja -olosuhteet"},"https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-access-conditions":{en:"Tunnel access conditions",fi:"Tunneleiden käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-closures-and-access-conditions":{en:"Tunnel closures and access conditions",fi:"Tunneleiden sulkemiset ja käyttörajoitukset"},"https://w3id.org/mobilitydcat-ap/mobility-theme/vehicle-details":{en:"Vehicle details",fi:"Ajoneuvojen tiedot"},"https://w3id.org/mobilitydcat-ap/mobility-theme/waiting-time-at-border-crossings-to-non-eu-member-states":{en:"Waiting time at border crossings to non-EU Member States",fi:"Odotusaika rajanylityspaikoilla EU:n ulkopuolisiin maihin"},"https://w3id.org/mobilitydcat-ap/mobility-theme/waterways-and-water-bodies":{en:"Waterways and water bodies",fi:"Vesiväylät ja vesistöt"}};function k(t){return"string"==typeof t&&v.has(t)}const x={state:{},initialize(){y.apply(this),this.state={topMobilityTheme:this._getInitialMobilityTheme()};this._getTopMobilityThemeSelector().on("change",this._onTopMobilityThemeChanged),this._onStateUpdate(this._handleTopMobilityThemeChanged),this._subThemeSelectorViewUpdate(void 0,this.state)},teardown:function(){this._stateListeners=void 0},_getInitialMobilityTheme(){const t=this._getTopMobilityThemeSelector().val();return k(t)?t:void 0},_getInitialSubMobilityTheme(){const t=this._getInitialSubMobilityThemeSelector().val();return"string"==typeof(e=t)&&_.has(e)?t:void 0;var e},_getTopMobilityThemeSelector(){return this.$("#field-mobility_theme")},_getInitialSubMobilityThemeSelector(){return this.$("#mobility_theme_sub_value")},_getSubMobilityThemeSelector(){return this.$("#field-mobility_theme_sub")},_onTopMobilityThemeChanged(t){if(t.target instanceof HTMLSelectElement){const e=t.target.value;if(!k(e))throw new Error(`Invalid mobility theme: ${e}`);this._mergeState({topMobilityTheme:e})}},_stateChangedKeys(t,e){const i=new Set;for(const a in t)a in e?t[a]!==e[a]&&i.add(a):i.add(a);for(const a in e)a in t||i.add(a);return i},_triggerListeners(t,e){if(this._stateListeners)for(const i of this._stateListeners)i(t,e)},_updateState(t){const e=this.state;this.state=t;const i=this._stateChangedKeys(e,t);return this._triggerListeners(e,i),t},_mergeState(t){const e=this.state,i={...this.state,...t};this.state=i;const a=this._stateChangedKeys(e,i);return this._triggerListeners(e,a),i},_onStateUpdate(t){return this._stateListeners?this._stateListeners.push(t):this._stateListeners=[t],()=>{this._stateListeners&&(this._stateListeners=this._stateListeners.filter(e=>e!==t))}},_handleTopMobilityThemeChanged(t,e){e.has("topMobilityTheme")&&this._subThemeSelectorViewUpdate(t,this.state)},_subThemeSelectorViewUpdate(t,e){function i(t){return"object"==typeof t&&!!t.subMobilityThemeSelectorParent&&!!t.subMobilityThemeSelector}function a(){const t=this._getSubMobilityThemeSelector().parentsUntil("form").filter("div.form-group");"none"!==t.css("display")?t.css("display","none"):t.css("display","")}const o=void 0===t,s=t?.topMobilityTheme!==e.topMobilityTheme;if(o||s){if(e.topMobilityTheme){const t=b[e.topMobilityTheme].map(t=>t),o=this._getInitialSubMobilityTheme();if(t?.length>0){(function(){if(i(e)){e.subMobilityThemeSelectorParent.append(e.subMobilityThemeSelector),a.apply(this);const t={...e},i=new Set(["subMobilityThemeSelector","subMobilityThemeSelectorParent"]),o=Object.keys(t).reduce((e,a)=>(i.has(a)||(e[a]=t[a]),e),{});this._updateState(o)}}).apply(this);const s=function(t,e){const i=t.map(t=>{const i=document.createElement("option");i.value=t;const a=$("html").attr("lang")??"en";return i.text=w[t][a]??w[t].en,t===e&&(i.selected=!0),i}),a=document.createElement("option");return a.value="",a.text="",e||(a.selected=!0),i.unshift(a),i.sort((t,e)=>t.text.localeCompare(e.text)),i}.apply(this,[t,o]);return void function(t){this._getSubMobilityThemeSelector().empty().append(t)}.apply(this,[s])}}(function(){if(!i(e)){a.apply(this);const t=this._getSubMobilityThemeSelector().parent(),e=this._getSubMobilityThemeSelector().detach();this._mergeState({subMobilityThemeSelector:e,subMobilityThemeSelectorParent:t})}}).apply(this)}}};ckan.module("digitraffic_core_dataset_form_wrapper",x);const S={initialize(){y.apply(this);const t=window.matchMedia("(min-width: 768px)");t.addEventListener("change",this._handleMediaQueryChange),this._handleMediaQueryChange(t)},_handleMediaQueryChange(t){const e=$('[data-form-layout-wrapper="left"]'),i=$('[data-form-layout-wrapper="right"]'),a=e.length>0,o=i.length>0;if(t.matches){if(!a&&!o){const t=$(".left-1, .left-2"),e=$(".right-1, .right-2"),i="display: flex; flex-wrap: nowrap; gap: 1rem; flex-direction: column;",a=document.createElement("div"),o=document.createElement("div");a.setAttribute("data-form-layout-wrapper","left"),o.setAttribute("data-form-layout-wrapper","right"),a.style=i+" grid-area: left-1-start / left-1-start / left-2-end / left-2-end;",t.wrapAll(a),o.style=i+" grid-area: right-1-start / right-1-start / right-2-end / right-2-end;",e.wrapAll(o)}}else a&&o&&(e.children().unwrap(),i.children().unwrap())}};ckan.module("digitraffic_core_form_layout",S);const E={options:{is_url:!1,is_upload:!1,field_upload:"image_upload",field_url:"image_url",field_clear:"clear_upload",field_name:"name",upload_label:"",previous_upload:!1},field_url:$(),field_image:$(),field_url_input:$(),field_name:$(),field_clear:$(),label_location:$(),button_url:$(),button_upload:$(),fields:$(),is_data_resource:!1,previousUpload:!1,_nameIsDirty:!1,input:$(),initialize(){y.apply(this);const t=this.options,e='input[name="'+t.field_upload+'"]',i='input[name="'+t.field_url+'"]',a='input[name="'+t.field_clear+'"]',o='input[name="'+t.field_name+'"]';this.input=$(e,this.el),this.field_url=$(i,this.el).parents(".form-group"),this.field_image=this.input.parents(".form-group"),this.field_url_input=$("input",this.field_url),this.field_name=this.el.parents("form").find(o),this.label_location=$('label[for="field-image-url"]'),this.is_data_resource="url"===this.options.field_url&&"upload"===this.options.field_upload,this.previousUpload=this.options.previous_upload;const s=$(a,this.el);s.length>0&&s.parents(".form-group").remove(),this.field_clear=$('<input type="hidden" name="'+t.field_clear+'">').appendTo(this.el),this.button_upload=$('<a href="javascript:;" class="btn btn-secondary"><i class="fa fa-cloud-upload"></i>'+this._("Upload")+"</a>").insertAfter(this.input),this.previousUpload&&$('<div class="error-inline"><i class="fa fa-warning"></i> '+this._("Please select the file to upload again")+"</div>").appendTo(this.field_image);const n=this._("Remove");if($('<a href="javascript:;" class="btn btn-danger btn-remove-url">'+n+"</a>").prop("title",n).on("click",this._onRemove).insertBefore(this.field_url_input),$('label[for="field-image-upload"]').text(t.upload_label||this._("Image")),this.input.on("mouseover",this._onInputMouseOver).on("mouseout",this._onInputMouseOut).on("change",this._onInputChange).prop("title",this._("Upload a file on your computer")).css("width",this.button_upload.outerWidth()??0),this.fields=$("<i />").add(this.button_upload).add(this.input).add(this.field_url).add(this.field_image),this.field_name.on("change",this._onModifyName),this.field_name.val()&&(this._nameIsDirty=!0),t.is_url)this._showOnlyFieldUrl(),this._updateUrlLabel(this._("URL"));else if(t.is_upload){this._showOnlyFieldUrl(),this.field_url_input.prop("readonly",!0);const t=this._fileNameFromUpload(String(this.field_url_input.val())??"");this.field_url_input.val(t),this._updateUrlLabel(this._("File"))}else this._showOnlyButtons()},_fileNameFromUpload:function(t){return/^\/base\/images/.test(t)?t:t=(t=(t=t.substring(0,-1===t.indexOf("#")?t.length:t.indexOf("#"))).substring(0,-1===t.indexOf("?")?t.length:t.indexOf("?"))).substring(t.lastIndexOf("/")+1,t.length)},_updateUrlLabel:function(t){this.is_data_resource&&this.label_location.text(t)},_onRemove:function(){this._showOnlyButtons(),this.field_url_input.val(""),this.field_url_input.prop("readonly",!1),this.field_clear.val("true")},_onInputChange:function(){let t=this.input.val()??"".split(/^C:\\fakepath\\/).pop()??"";const e=!!document.DOCUMENT_NODE,i=!e&&!!window.StyleMedia;if(e||i){const e=String(t).match(/[^\\\/]+$/);t=e?e[0]:String(t)}this.field_url_input.val(t),this.field_url_input.prop("readonly",!0),this.field_clear.val(""),this._showOnlyFieldUrl(),this._autoName(String(t)),this._updateUrlLabel(this._("File"))},_showOnlyButtons:function(){this.fields.hide(),this.button_upload.add(this.field_image).add(this.input).show()},_showOnlyFieldUrl:function(){this.fields.hide(),this.field_url.show()},_onInputMouseOver:function(){this.button_upload.addClass("hover")},_onInputMouseOut:function(){this.button_upload.removeClass("hover")},_onModifyName:function(){this._nameIsDirty=!0},_onFromWebBlur:function(){const t=this.field_url_input.val()??"",e=String(t).match(/([^\/]+)\/?$/);e&&e[1]&&this._autoName(e[1])},_autoName:function(t){this._nameIsDirty||this.field_name.val(t)}};ckan.module("digitraffic_image_upload",E);const A={initialize(){y.apply(this)}};ckan.module("digitraffic_core_iri_fragment_inputs",A);const M={initialize(){y.apply(this);const t=this._getForm(),e=this._getFormInput(),i=this._getLanguageDropdown(),a=this._getLanguageOptions();i.on("click",this._toggleLanguageDropdownMouseOpen),i.on("keydown",this._toggleLanguageDropdownKeyboardOpen),a.each((i,a)=>{const o=$(a);o.on("click",()=>this._submitFormMouse(o,e,t)),o.on("keydown",i=>this._submitFormKeyboard(i,o,e,t))})},_toggleLanguageDropdownMouseOpen(t){t.target&&t.target.classList.toggle("open")},_toggleLanguageDropdownKeyboardOpen(t){"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),t.target&&t.target.classList.toggle("open"))},_submitFormMouse(t,e,i){const a=t.attr("data-value");e&&a&&e.val(a),i&&i.trigger("submit")},_submitFormKeyboard(t,e,i,a){if("Enter"===t.key||" "===t.key){const t=e.attr("data-value");i&&t&&i.val(t),a&&a.trigger("submit")}},_getForm(){return this.$("#language-menu-form")},_getFormInput(){return this.$("#language-option-hidden")},_getLanguageDropdown(){return this.$(".custom-language-dropdown")},_getLanguageOptions(){return this.$(".custom-language-option")}};ckan.module("digitraffic_core_language_menu",M);const T={initialize(){y.apply(this);this._getToggleButtons().children(".language-toggle-button").each((t,e)=>{const i=$(e),a=i.attr("id");i.on("click",t=>{t.preventDefault();this.$(`#field-${a}`).parent().parent().removeClass("hidden"),i.addClass("hidden")})});this._getCloseButtons().each((t,e)=>{const i=$(e),a=i.attr("id");i.on("click",t=>{t.preventDefault();$(`#${a}.language-toggle-button`).removeClass("hidden"),i.parent().parent().addClass("hidden");this.$(`#field-${a}`).val("")})})},_getToggleButtons(){return this.$(".language-toggle-buttons")},_getCloseButtons(){return this.$(".hide-language-input")}};ckan.module("digitraffic_core_language_toggle_buttons",T);const C={name:"fds-size-3",value:"24px"},P=class{get shadowRoot(){return this.__host.__shadowRoot}constructor(t){this.ariaActiveDescendantElement=null,this.ariaAtomic="",this.ariaAutoComplete="",this.ariaBrailleLabel="",this.ariaBrailleRoleDescription="",this.ariaBusy="",this.ariaChecked="",this.ariaColCount="",this.ariaColIndex="",this.ariaColIndexText="",this.ariaColSpan="",this.ariaControlsElements=null,this.ariaCurrent="",this.ariaDescribedByElements=null,this.ariaDescription="",this.ariaDetailsElements=null,this.ariaDisabled="",this.ariaErrorMessageElements=null,this.ariaExpanded="",this.ariaFlowToElements=null,this.ariaHasPopup="",this.ariaHidden="",this.ariaInvalid="",this.ariaKeyShortcuts="",this.ariaLabel="",this.ariaLabelledByElements=null,this.ariaLevel="",this.ariaLive="",this.ariaModal="",this.ariaMultiLine="",this.ariaMultiSelectable="",this.ariaOrientation="",this.ariaOwnsElements=null,this.ariaPlaceholder="",this.ariaPosInSet="",this.ariaPressed="",this.ariaReadOnly="",this.ariaRelevant="",this.ariaRequired="",this.ariaRoleDescription="",this.ariaRowCount="",this.ariaRowIndex="",this.ariaRowIndexText="",this.ariaRowSpan="",this.ariaSelected="",this.ariaSetSize="",this.ariaSort="",this.ariaValueMax="",this.ariaValueMin="",this.ariaValueNow="",this.ariaValueText="",this.role="",this.form=null,this.labels=[],this.states=new Set,this.validationMessage="",this.validity={},this.willValidate=!0,this.__host=t}checkValidity(){return console.warn("`ElementInternals.checkValidity()` was called on the server.This method always returns true."),!0}reportValidity(){return!0}setFormValue(){}setValidity(){}};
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
var j,L,R,O,z,N,U,D,I,B,V,F,H=function(t,e,i,a,o){if("m"===a)throw new TypeError("Private method is not writable");if("a"===a&&!o)throw new TypeError("Private accessor was defined without a setter");if("function"==typeof e?t!==e||!o:!e.has(t))throw new TypeError("Cannot write private member to an object whose class did not declare it");return"a"===a?o.call(t,i):o?o.value=i:e.set(t,i),i},W=function(t,e,i,a){if("a"===i&&!a)throw new TypeError("Private accessor was defined without a getter");if("function"==typeof e?t!==e||!a:!e.has(t))throw new TypeError("Cannot read private member from an object whose class did not declare it");return"m"===i?a:"a"===i?a.call(t):a?a.value:e.get(t)};const K={__proto__:null,enumerable:!0};Object.freeze(K);const Y=(B=class{constructor(t,e={}){if(j.set(this,!1),L.set(this,!1),R.set(this,!1),O.set(this,!1),z.set(this,Date.now()),N.set(this,!1),U.set(this,void 0),D.set(this,void 0),I.set(this,void 0),this.NONE=0,this.CAPTURING_PHASE=1,this.AT_TARGET=2,this.BUBBLING_PHASE=3,0===arguments.length)throw new Error("The type argument must be specified");if("object"!=typeof e||!e)throw new Error('The "options" argument must be an object');const{bubbles:i,cancelable:a,composed:o}=e;H(this,j,!!a,"f"),H(this,L,!!i,"f"),H(this,R,!!o,"f"),H(this,U,`${t}`,"f"),H(this,D,null,"f"),H(this,I,!1,"f")}initEvent(t,e,i){throw new Error("Method not implemented.")}stopImmediatePropagation(){this.stopPropagation()}preventDefault(){H(this,O,!0,"f")}get target(){return W(this,D,"f")}get currentTarget(){return W(this,D,"f")}get srcElement(){return W(this,D,"f")}get type(){return W(this,U,"f")}get cancelable(){return W(this,j,"f")}get defaultPrevented(){return W(this,j,"f")&&W(this,O,"f")}get timeStamp(){return W(this,z,"f")}composedPath(){return W(this,I,"f")?[W(this,D,"f")]:[]}get returnValue(){return!W(this,j,"f")||!W(this,O,"f")}get bubbles(){return W(this,L,"f")}get composed(){return W(this,R,"f")}get eventPhase(){return W(this,I,"f")?B.AT_TARGET:B.NONE}get cancelBubble(){return W(this,N,"f")}set cancelBubble(t){t&&H(this,N,!0,"f")}stopPropagation(){H(this,N,!0,"f")}get isTrusted(){return!1}},j=new WeakMap,L=new WeakMap,R=new WeakMap,O=new WeakMap,z=new WeakMap,N=new WeakMap,U=new WeakMap,D=new WeakMap,I=new WeakMap,B.NONE=0,B.CAPTURING_PHASE=1,B.AT_TARGET=2,B.BUBBLING_PHASE=3,B);Object.defineProperties(Y.prototype,{initEvent:K,stopImmediatePropagation:K,preventDefault:K,target:K,currentTarget:K,srcElement:K,type:K,cancelable:K,defaultPrevented:K,timeStamp:K,composedPath:K,returnValue:K,bubbles:K,composed:K,eventPhase:K,cancelBubble:K,stopPropagation:K,isTrusted:K});const G=(F=class extends Y{constructor(t,e={}){super(t,e),V.set(this,void 0),H(this,V,e?.detail??null,"f")}initCustomEvent(t,e,i,a){throw new Error("Method not implemented.")}get detail(){return W(this,V,"f")}},V=new WeakMap,F);Object.defineProperties(G.prototype,{detail:K});const q=Y,Q=G;
/**
   * @license
   * Copyright 2024 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var Z;(Z=class{constructor(){this.STYLE_RULE=1,this.CHARSET_RULE=2,this.IMPORT_RULE=3,this.MEDIA_RULE=4,this.FONT_FACE_RULE=5,this.PAGE_RULE=6,this.NAMESPACE_RULE=10,this.KEYFRAMES_RULE=7,this.KEYFRAME_RULE=8,this.SUPPORTS_RULE=12,this.COUNTER_STYLE_RULE=11,this.FONT_FEATURE_VALUES_RULE=14,this.MARGIN_RULE=9,this.__parentStyleSheet=null,this.cssText=""}get parentRule(){return null}get parentStyleSheet(){return this.__parentStyleSheet}get type(){return 0}}).STYLE_RULE=1,Z.CHARSET_RULE=2,Z.IMPORT_RULE=3,Z.MEDIA_RULE=4,Z.FONT_FACE_RULE=5,Z.PAGE_RULE=6,Z.NAMESPACE_RULE=10,Z.KEYFRAMES_RULE=7,Z.KEYFRAME_RULE=8,Z.SUPPORTS_RULE=12,Z.COUNTER_STYLE_RULE=11,Z.FONT_FEATURE_VALUES_RULE=14,Z.MARGIN_RULE=9,
/**
   * @license
   * Copyright 2019 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
globalThis.Event??=q,globalThis.CustomEvent??=Q;const J=Symbol(),X=t=>"boolean"==typeof t?t:t?.capture??!1,tt={__proto__:null,enumerable:!0};Object.freeze(tt);class et{constructor(){this.__eventListeners=new Map,this.__captureEventListeners=new Map}addEventListener(t,e,i){if(null==e)return;const a=X(i)?this.__captureEventListeners:this.__eventListeners;let o=a.get(t);if(void 0===o)o=new Map,a.set(t,o);else if(o.has(e))return;const s="object"==typeof i&&i?i:{};s.signal?.addEventListener("abort",()=>this.removeEventListener(t,e,i)),o.set(e,s??{})}removeEventListener(t,e,i){if(null==e)return;const a=X(i)?this.__captureEventListeners:this.__eventListeners,o=a.get(t);void 0!==o&&(o.delete(e),o.size||a.delete(t))}dispatchEvent(t){let e=this.__resolveFullEventPath();!t.composed&&this.__host&&(e=e.slice(0,e.indexOf(this.__host)));let i=!1,a=!1,o=q.NONE,s=null,n=null,r=null;const l=t.stopPropagation,d=t.stopImmediatePropagation;Object.defineProperties(t,{target:{get:()=>s??n,...tt},srcElement:{get:()=>t.target,...tt},currentTarget:{get:()=>r,...tt},eventPhase:{get:()=>o,...tt},composedPath:{value:()=>e,...tt},stopPropagation:{value:()=>{i=!0,l.call(t)},...tt},stopImmediatePropagation:{value:()=>{a=!0,d.call(t)},...tt}});const h=(e,i,a)=>{"function"==typeof e?e(t):"function"==typeof e?.handleEvent&&e.handleEvent(t),i.once&&a.delete(e)},p=()=>(r=null,o=q.NONE,!t.defaultPrevented),c=e.slice().reverse();s=this.__host&&t.composed?null:this;const m=t=>{for(n=this;n.__host&&t.includes(n.__host);)n=n.__host};for(const e of c){s||n&&n!==e.__host||m(c.slice(c.indexOf(e))),r=e,o=e===t.target?q.AT_TARGET:q.CAPTURING_PHASE;const l=e.__captureEventListeners.get(t.type);if(l)for(const[t,e]of l)if(h(t,e,l),a)return p();if(i)return p()}const g=t.bubbles?e:[this];n=null;for(const e of g){s||n&&e!==n.__host||m(g.slice(0,g.indexOf(e)+1)),r=e,o=e===t.target?q.AT_TARGET:q.BUBBLING_PHASE;const l=e.__eventListeners.get(t.type);if(l)for(const[t,e]of l)if(h(t,e,l),a)return p();if(i)return p()}return p()}__resolveFullEventPath(){return this.__eventPathCache?this.__eventPathCache:this.__eventTargetParent?this.__eventPathCache=[this,...this.__eventTargetParent.__resolveFullEventPath()]:this.__eventPathCache=[this,nt,yt]}}const it=new WeakMap,at=t=>{let e=it.get(t);return void 0===e&&it.set(t,e=new Map),e},ot=class extends et{getRootNode(t){if(t?.composed)return rt;const e=this.__host;return e?.__shadowRoot??rt}},st=class extends ot{get adoptedStyleSheets(){return[]}createTreeWalker(){return{}}createTextNode(){return{}}createElement(){return{}}},nt=new st,rt=nt,lt=class extends ot{constructor(t){if(super(),t!==J)throw new TypeError("Illegal constructor");Object.assign(this,globalThis,{CustomElementRegistry:mt,customElements:gt,document:rt,Document:st,Element:dt,EventTarget:et,HTMLElement:ht,Node:ot,ShadowRoot:ct,window:this,Window:lt})}},dt=class extends ot{constructor(){super(...arguments),this.__shadowRootMode=null,this.__shadowRoot=null,this.__internals=null}get attributes(){return Array.from(at(this)).map(([t,e])=>({name:t,value:e}))}get shadowRoot(){return"closed"===this.__shadowRootMode?null:this.__shadowRoot}get localName(){return this.constructor.__localName}get tagName(){return this.localName?.toUpperCase()}setAttribute(t,e){at(this).set(t,String(e))}removeAttribute(t){at(this).delete(t)}toggleAttribute(t,e){return this.hasAttribute(t)?!(void 0===e||!e)||(this.removeAttribute(t),!1):!(void 0!==e&&!e)&&(this.setAttribute(t,""),!0)}hasAttribute(t){return at(this).has(t)}attachShadow(t){this.__shadowRootMode=t.mode;const e=new ct(J,t);return e.__eventTargetParent=this,e.__host=this,this.__shadowRoot=e}attachInternals(){if(null!==this.__internals)throw new Error("Failed to execute 'attachInternals' on 'HTMLElement': ElementInternals for the specified element was already attached.");const t=new P(this);return this.__internals=t,t}getAttribute(t){return at(this).get(t)??null}},ht=class extends dt{},pt=ht,ct=class extends ot{get host(){return this.__host}constructor(t,e){if(super(),t!=t)throw new TypeError("Illegal constructor");this.mode=e.mode}};globalThis.litServerRoot??=Object.defineProperty(new pt,"localName",{get:()=>"lit-server-root"});class mt{constructor(){this.__definitions=new Map,this.__reverseDefinitions=new Map,this.__pendingWhenDefineds=new Map}define(t,e){if(this.__definitions.has(t)){if("development"!==process.env.NODE_ENV)throw new Error(`Failed to execute 'define' on 'CustomElementRegistry': the name "${t}" has already been used with this registry`);console.warn(`'CustomElementRegistry' already has "${t}" defined. This may have been caused by live reload or hot module replacement in which case it can be safely ignored.\nMake sure to test your application with a production build as repeat registrations will throw in production.`)}if(this.__reverseDefinitions.has(e))throw new Error(`Failed to execute 'define' on 'CustomElementRegistry': the constructor has already been used with this registry for the tag name ${this.__reverseDefinitions.get(e)}`);e.__localName=t,this.__definitions.set(t,{ctor:e,observedAttributes:e.observedAttributes??[]}),this.__reverseDefinitions.set(e,t),this.__pendingWhenDefineds.get(t)?.resolve(e),this.__pendingWhenDefineds.delete(t)}get(t){const e=this.__definitions.get(t);return e?.ctor}getName(t){return this.__reverseDefinitions.get(t)??null}initialize(t){throw new Error("customElements.initialize is not currently supported in SSR. Please file a bug if you need it.")}upgrade(t){throw new Error("customElements.upgrade is not currently supported in SSR. Please file a bug if you need it.")}async whenDefined(t){const e=this.__definitions.get(t);if(e)return e.ctor;let i=this.__pendingWhenDefineds.get(t);return i||(i=function(){let t,e;return{promise:new Promise((i,a)=>{t=i,e=a}),resolve:t,reject:e}}(),this.__pendingWhenDefineds.set(t,i)),i.promise}}const gt=new mt,yt=new lt(J),ut=globalThis,ft=ut.ShadowRoot&&(void 0===ut.ShadyCSS||ut.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,bt=Symbol(),vt=new WeakMap;let _t=class{constructor(t,e,i){if(this._$cssResult$=!0,i!==bt)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const e=this.t;if(ft&&void 0===t){const i=void 0!==e&&1===e.length;i&&(t=vt.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),i&&vt.set(e,t))}return t}toString(){return this.cssText}};const wt=t=>new _t("string"==typeof t?t:t+"",void 0,bt),$t=(t,...e)=>{const i=1===t.length?t[0]:e.reduce((e,i,a)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+t[a+1],t[0]);return new _t(i,t,bt)},kt=(t,e)=>{ft?t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet):e.forEach(e=>{const i=document.createElement("style"),a=ut.litNonce;void 0!==a&&i.setAttribute("nonce",a),i.textContent=e.cssText,t.appendChild(i)})},xt=ft||void 0===ut.CSSStyleSheet?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const i of t.cssRules)e+=i.cssText;return wt(e)})(t):t;
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */var St,Et;const At=globalThis;null!==(St=At.customElements)&&void 0!==St||(At.customElements=gt);const Mt=At.trustedTypes,Tt=Mt?Mt.emptyScript:"",Ct=At.reactiveElementPolyfillSupport,Pt={toAttribute(t,e){switch(e){case Boolean:t=t?Tt:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let i=t;switch(e){case Boolean:i=null!==t;break;case Number:i=null===t?null:Number(t);break;case Object:case Array:try{i=JSON.parse(t)}catch(t){i=null}}return i}},jt=(t,e)=>e!==t&&(e==e||t==t),Lt={attribute:!0,type:String,converter:Pt,reflect:!1,hasChanged:jt},Rt="finalized";let Ot=class extends(globalThis.HTMLElement??pt){constructor(){super(),this._$Ei=new Map,this.isUpdatePending=!1,this.hasUpdated=!1,this._$El=null,this._$Eu()}static addInitializer(t){var e;this.finalize(),(null!==(e=this.h)&&void 0!==e?e:this.h=[]).push(t)}static get observedAttributes(){this.finalize();const t=[];return this.elementProperties.forEach((e,i)=>{const a=this._$Ep(i,e);void 0!==a&&(this._$Ev.set(a,i),t.push(a))}),t}static createProperty(t,e=Lt){if(e.state&&(e.attribute=!1),this.finalize(),this.elementProperties.set(t,e),!e.noAccessor&&!this.prototype.hasOwnProperty(t)){const i="symbol"==typeof t?Symbol():"__"+t,a=this.getPropertyDescriptor(t,i,e);void 0!==a&&Object.defineProperty(this.prototype,t,a)}}static getPropertyDescriptor(t,e,i){return{get(){return this[e]},set(a){const o=this[t];this[e]=a,this.requestUpdate(t,o,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)||Lt}static finalize(){if(this.hasOwnProperty(Rt))return!1;this[Rt]=!0;const t=Object.getPrototypeOf(this);if(t.finalize(),void 0!==t.h&&(this.h=[...t.h]),this.elementProperties=new Map(t.elementProperties),this._$Ev=new Map,this.hasOwnProperty("properties")){const t=this.properties,e=[...Object.getOwnPropertyNames(t),...Object.getOwnPropertySymbols(t)];for(const i of e)this.createProperty(i,t[i])}return this.elementStyles=this.finalizeStyles(this.styles),!0}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const i=new Set(t.flat(1/0).reverse());for(const t of i)e.unshift(xt(t))}else void 0!==t&&e.push(xt(t));return e}static _$Ep(t,e){const i=e.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof t?t.toLowerCase():void 0}_$Eu(){var t;this._$E_=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$Eg(),this.requestUpdate(),null===(t=this.constructor.h)||void 0===t||t.forEach(t=>t(this))}addController(t){var e,i;(null!==(e=this._$ES)&&void 0!==e?e:this._$ES=[]).push(t),void 0!==this.renderRoot&&this.isConnected&&(null===(i=t.hostConnected)||void 0===i||i.call(t))}removeController(t){var e;null===(e=this._$ES)||void 0===e||e.splice(this._$ES.indexOf(t)>>>0,1)}_$Eg(){this.constructor.elementProperties.forEach((t,e)=>{this.hasOwnProperty(e)&&(this._$Ei.set(e,this[e]),delete this[e])})}createRenderRoot(){var t;const e=null!==(t=this.shadowRoot)&&void 0!==t?t:this.attachShadow(this.constructor.shadowRootOptions);return kt(e,this.constructor.elementStyles),e}connectedCallback(){var t;void 0===this.renderRoot&&(this.renderRoot=this.createRenderRoot()),this.enableUpdating(!0),null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostConnected)||void 0===e?void 0:e.call(t)})}enableUpdating(t){}disconnectedCallback(){var t;null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostDisconnected)||void 0===e?void 0:e.call(t)})}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$EO(t,e,i=Lt){var a;const o=this.constructor._$Ep(t,i);if(void 0!==o&&!0===i.reflect){const s=(void 0!==(null===(a=i.converter)||void 0===a?void 0:a.toAttribute)?i.converter:Pt).toAttribute(e,i.type);this._$El=t,null==s?this.removeAttribute(o):this.setAttribute(o,s),this._$El=null}}_$AK(t,e){var i;const a=this.constructor,o=a._$Ev.get(t);if(void 0!==o&&this._$El!==o){const t=a.getPropertyOptions(o),s="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==(null===(i=t.converter)||void 0===i?void 0:i.fromAttribute)?t.converter:Pt;this._$El=o,this[o]=s.fromAttribute(e,t.type),this._$El=null}}requestUpdate(t,e,i){let a=!0;void 0!==t&&(((i=i||this.constructor.getPropertyOptions(t)).hasChanged||jt)(this[t],e)?(this._$AL.has(t)||this._$AL.set(t,e),!0===i.reflect&&this._$El!==t&&(void 0===this._$EC&&(this._$EC=new Map),this._$EC.set(t,i))):a=!1),!this.isUpdatePending&&a&&(this._$E_=this._$Ej())}async _$Ej(){this.isUpdatePending=!0;try{await this._$E_}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){var t;if(!this.isUpdatePending)return;this.hasUpdated,this._$Ei&&(this._$Ei.forEach((t,e)=>this[e]=t),this._$Ei=void 0);let e=!1;const i=this._$AL;try{e=this.shouldUpdate(i),e?(this.willUpdate(i),null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostUpdate)||void 0===e?void 0:e.call(t)}),this.update(i)):this._$Ek()}catch(t){throw e=!1,this._$Ek(),t}e&&this._$AE(i)}willUpdate(t){}_$AE(t){var e;null===(e=this._$ES)||void 0===e||e.forEach(t=>{var e;return null===(e=t.hostUpdated)||void 0===e?void 0:e.call(t)}),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$Ek(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$E_}shouldUpdate(t){return!0}update(t){void 0!==this._$EC&&(this._$EC.forEach((t,e)=>this._$EO(e,this[e],t)),this._$EC=void 0),this._$Ek()}updated(t){}firstUpdated(t){}};
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var zt;Ot[Rt]=!0,Ot.elementProperties=new Map,Ot.elementStyles=[],Ot.shadowRootOptions={mode:"open"},null==Ct||Ct({ReactiveElement:Ot}),(null!==(Et=At.reactiveElementVersions)&&void 0!==Et?Et:At.reactiveElementVersions=[]).push("1.6.3");const Nt=globalThis,Ut=Nt.trustedTypes,Dt=Ut?Ut.createPolicy("lit-html",{createHTML:t=>t}):void 0,It="$lit$",Bt=`lit$${(Math.random()+"").slice(9)}$`,Vt="?"+Bt,Ft=`<${Vt}>`,Ht=void 0===Nt.document?{createTreeWalker:()=>({})}:document,Wt=()=>Ht.createComment(""),Kt=t=>null===t||"object"!=typeof t&&"function"!=typeof t,Yt=Array.isArray,Gt="[ \t\n\f\r]",qt=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,Qt=/-->/g,Zt=/>/g,Jt=RegExp(`>|${Gt}(?:([^\\s"'>=/]+)(${Gt}*=${Gt}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),Xt=/'/g,te=/"/g,ee=/^(?:script|style|textarea|title)$/i,ie=(t=>(e,...i)=>({_$litType$:t,strings:e,values:i}))(1),ae=Symbol.for("lit-noChange"),oe=Symbol.for("lit-nothing"),se=new WeakMap,ne=Ht.createTreeWalker(Ht,129,null,!1);function re(t,e){if(!Array.isArray(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==Dt?Dt.createHTML(e):e}const le=(t,e)=>{const i=t.length-1,a=[];let o,s=2===e?"<svg>":"",n=qt;for(let e=0;e<i;e++){const i=t[e];let r,l,d=-1,h=0;for(;h<i.length&&(n.lastIndex=h,l=n.exec(i),null!==l);)h=n.lastIndex,n===qt?"!--"===l[1]?n=Qt:void 0!==l[1]?n=Zt:void 0!==l[2]?(ee.test(l[2])&&(o=RegExp("</"+l[2],"g")),n=Jt):void 0!==l[3]&&(n=Jt):n===Jt?">"===l[0]?(n=null!=o?o:qt,d=-1):void 0===l[1]?d=-2:(d=n.lastIndex-l[2].length,r=l[1],n=void 0===l[3]?Jt:'"'===l[3]?te:Xt):n===te||n===Xt?n=Jt:n===Qt||n===Zt?n=qt:(n=Jt,o=void 0);const p=n===Jt&&t[e+1].startsWith("/>")?" ":"";s+=n===qt?i+Ft:d>=0?(a.push(r),i.slice(0,d)+It+i.slice(d)+Bt+p):i+Bt+(-2===d?(a.push(void 0),e):p)}return[re(t,s+(t[i]||"<?>")+(2===e?"</svg>":"")),a]};class de{constructor({strings:t,_$litType$:e},i){let a;this.parts=[];let o=0,s=0;const n=t.length-1,r=this.parts,[l,d]=le(t,e);if(this.el=de.createElement(l,i),ne.currentNode=this.el.content,2===e){const t=this.el.content,e=t.firstChild;e.remove(),t.append(...e.childNodes)}for(;null!==(a=ne.nextNode())&&r.length<n;){if(1===a.nodeType){if(a.hasAttributes()){const t=[];for(const e of a.getAttributeNames())if(e.endsWith(It)||e.startsWith(Bt)){const i=d[s++];if(t.push(e),void 0!==i){const t=a.getAttribute(i.toLowerCase()+It).split(Bt),e=/([.?@])?(.*)/.exec(i);r.push({type:1,index:o,name:e[2],strings:t,ctor:"."===e[1]?ge:"?"===e[1]?ue:"@"===e[1]?fe:me})}else r.push({type:6,index:o})}for(const e of t)a.removeAttribute(e)}if(ee.test(a.tagName)){const t=a.textContent.split(Bt),e=t.length-1;if(e>0){a.textContent=Ut?Ut.emptyScript:"";for(let i=0;i<e;i++)a.append(t[i],Wt()),ne.nextNode(),r.push({type:2,index:++o});a.append(t[e],Wt())}}}else if(8===a.nodeType)if(a.data===Vt)r.push({type:2,index:o});else{let t=-1;for(;-1!==(t=a.data.indexOf(Bt,t+1));)r.push({type:7,index:o}),t+=Bt.length-1}o++}}static createElement(t,e){const i=Ht.createElement("template");return i.innerHTML=t,i}}function he(t,e,i=t,a){var o,s,n,r;if(e===ae)return e;let l=void 0!==a?null===(o=i._$Co)||void 0===o?void 0:o[a]:i._$Cl;const d=Kt(e)?void 0:e._$litDirective$;return(null==l?void 0:l.constructor)!==d&&(null===(s=null==l?void 0:l._$AO)||void 0===s||s.call(l,!1),void 0===d?l=void 0:(l=new d(t),l._$AT(t,i,a)),void 0!==a?(null!==(n=(r=i)._$Co)&&void 0!==n?n:r._$Co=[])[a]=l:i._$Cl=l),void 0!==l&&(e=he(t,l._$AS(t,e.values),l,a)),e}class pe{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){var e;const{el:{content:i},parts:a}=this._$AD,o=(null!==(e=null==t?void 0:t.creationScope)&&void 0!==e?e:Ht).importNode(i,!0);ne.currentNode=o;let s=ne.nextNode(),n=0,r=0,l=a[0];for(;void 0!==l;){if(n===l.index){let e;2===l.type?e=new ce(s,s.nextSibling,this,t):1===l.type?e=new l.ctor(s,l.name,l.strings,this,t):6===l.type&&(e=new be(s,this,t)),this._$AV.push(e),l=a[++r]}n!==(null==l?void 0:l.index)&&(s=ne.nextNode(),n++)}return ne.currentNode=Ht,o}v(t){let e=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}}class ce{constructor(t,e,i,a){var o;this.type=2,this._$AH=oe,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=a,this._$Cp=null===(o=null==a?void 0:a.isConnected)||void 0===o||o}get _$AU(){var t,e;return null!==(e=null===(t=this._$AM)||void 0===t?void 0:t._$AU)&&void 0!==e?e:this._$Cp}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===(null==t?void 0:t.nodeType)&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=he(this,t,e),Kt(t)?t===oe||null==t||""===t?(this._$AH!==oe&&this._$AR(),this._$AH=oe):t!==this._$AH&&t!==ae&&this._(t):void 0!==t._$litType$?this.g(t):void 0!==t.nodeType?this.$(t):(t=>Yt(t)||"function"==typeof(null==t?void 0:t[Symbol.iterator]))(t)?this.T(t):this._(t)}k(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}$(t){this._$AH!==t&&(this._$AR(),this._$AH=this.k(t))}_(t){this._$AH!==oe&&Kt(this._$AH)?this._$AA.nextSibling.data=t:this.$(Ht.createTextNode(t)),this._$AH=t}g(t){var e;const{values:i,_$litType$:a}=t,o="number"==typeof a?this._$AC(t):(void 0===a.el&&(a.el=de.createElement(re(a.h,a.h[0]),this.options)),a);if((null===(e=this._$AH)||void 0===e?void 0:e._$AD)===o)this._$AH.v(i);else{const t=new pe(o,this),e=t.u(this.options);t.v(i),this.$(e),this._$AH=t}}_$AC(t){let e=se.get(t.strings);return void 0===e&&se.set(t.strings,e=new de(t)),e}T(t){Yt(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let i,a=0;for(const o of t)a===e.length?e.push(i=new ce(this.k(Wt()),this.k(Wt()),this,this.options)):i=e[a],i._$AI(o),a++;a<e.length&&(this._$AR(i&&i._$AB.nextSibling,a),e.length=a)}_$AR(t=this._$AA.nextSibling,e){var i;for(null===(i=this._$AP)||void 0===i||i.call(this,!1,!0,e);t&&t!==this._$AB;){const e=t.nextSibling;t.remove(),t=e}}setConnected(t){var e;void 0===this._$AM&&(this._$Cp=t,null===(e=this._$AP)||void 0===e||e.call(this,t))}}class me{constructor(t,e,i,a,o){this.type=1,this._$AH=oe,this._$AN=void 0,this.element=t,this.name=e,this._$AM=a,this.options=o,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=oe}get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}_$AI(t,e=this,i,a){const o=this.strings;let s=!1;if(void 0===o)t=he(this,t,e,0),s=!Kt(t)||t!==this._$AH&&t!==ae,s&&(this._$AH=t);else{const a=t;let n,r;for(t=o[0],n=0;n<o.length-1;n++)r=he(this,a[i+n],e,n),r===ae&&(r=this._$AH[n]),s||(s=!Kt(r)||r!==this._$AH[n]),r===oe?t=oe:t!==oe&&(t+=(null!=r?r:"")+o[n+1]),this._$AH[n]=r}s&&!a&&this.j(t)}j(t){t===oe?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,null!=t?t:"")}}class ge extends me{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===oe?void 0:t}}const ye=Ut?Ut.emptyScript:"";class ue extends me{constructor(){super(...arguments),this.type=4}j(t){t&&t!==oe?this.element.setAttribute(this.name,ye):this.element.removeAttribute(this.name)}}class fe extends me{constructor(t,e,i,a,o){super(t,e,i,a,o),this.type=5}_$AI(t,e=this){var i;if((t=null!==(i=he(this,t,e,0))&&void 0!==i?i:oe)===ae)return;const a=this._$AH,o=t===oe&&a!==oe||t.capture!==a.capture||t.once!==a.once||t.passive!==a.passive,s=t!==oe&&(a===oe||o);o&&this.element.removeEventListener(this.name,this,a),s&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){var e,i;"function"==typeof this._$AH?this._$AH.call(null!==(i=null===(e=this.options)||void 0===e?void 0:e.host)&&void 0!==i?i:this.element,t):this._$AH.handleEvent(t)}}class be{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){he(this,t)}}const ve=Nt.litHtmlPolyfillSupport;null==ve||ve(de,ce),(null!==(zt=Nt.litHtmlVersions)&&void 0!==zt?zt:Nt.litHtmlVersions=[]).push("2.8.0");
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var _e,we;class $e extends Ot{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){var t,e;const i=super.createRenderRoot();return null!==(t=(e=this.renderOptions).renderBefore)&&void 0!==t||(e.renderBefore=i.firstChild),i}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,i)=>{var a,o;const s=null!==(a=null==i?void 0:i.renderBefore)&&void 0!==a?a:e;let n=s._$litPart$;if(void 0===n){const t=null!==(o=null==i?void 0:i.renderBefore)&&void 0!==o?o:null;s._$litPart$=n=new ce(e.insertBefore(Wt(),t),t,void 0,null!=i?i:{})}return n._$AI(t),n})(e,this.renderRoot,this.renderOptions)}connectedCallback(){var t;super.connectedCallback(),null===(t=this._$Do)||void 0===t||t.setConnected(!0)}disconnectedCallback(){var t;super.disconnectedCallback(),null===(t=this._$Do)||void 0===t||t.setConnected(!1)}render(){return ae}}$e.finalized=!0,$e._$litElement$=!0,null===(_e=globalThis.litElementHydrateSupport)||void 0===_e||_e.call(globalThis,{LitElement:$e});const ke=globalThis.litElementPolyfillSupport;null==ke||ke({LitElement:$e}),(null!==(we=globalThis.litElementVersions)&&void 0!==we?we:globalThis.litElementVersions=[]).push("3.3.3");const xe=wt("var(--fds-radius-compact, 2px)"),Se=wt("var(--fds-style-elevation-200, 0px 6px 6px 0px rgba(0, 0, 0, 0.23), 0px 3px 6px 0px rgba(0, 0, 0, 0.16))"),Ee=wt("var(--fds-typography-body-default-font-family, 'Public Sans')"),Ae=wt("var(--fds-typography-body-default-font-size, 16px)"),Me=wt("var(--fds-typography-body-default-letter-spacing, 0px)"),Te=wt("var(--fds-typography-body-default-line-height, 150%)"),Ce=wt("var(--fds-typography-body-default-font-weight, 400)"),Pe=wt("var(--fds-typography-body-default-display, inline-block)"),je=wt("var(--fds-typography-body-large-font-family, 'Public Sans')"),Le=wt("var(--fds-typography-body-large-font-size, 18px)"),Re=wt("var(--fds-typography-body-large-letter-spacing, 0px)"),Oe=wt("var(--fds-typography-body-large-line-height, 150%)"),ze=wt("var(--fds-typography-body-large-font-weight, 400)"),Ne=wt("var(--fds-typography-body-large-display, inline-block)"),Ue=wt("var(--fds-typography-body-micro-font-family, 'Public Sans')"),De=wt("var(--fds-typography-body-micro-font-size, 12px)"),Ie=wt("var(--fds-typography-body-micro-letter-spacing, 0px)"),Be=wt("var(--fds-typography-body-micro-line-height, 150%)"),Ve=wt("var(--fds-typography-body-micro-font-weight, 400)"),Fe=wt("var(--fds-typography-body-micro-display, inline-block)"),He=wt("var(--fds-typography-body-small-font-family, 'Public Sans')"),We=wt("var(--fds-typography-body-small-font-size, 14px)"),Ke=wt("var(--fds-typography-body-small-letter-spacing, 0px)"),Ye=wt("var(--fds-typography-body-small-line-height, 150%)"),Ge=wt("var(--fds-typography-body-small-font-weight, 400)"),qe=wt("var(--fds-typography-body-small-display, inline-block)"),Qe=wt("var(--fds-typography-emphasis-default-font-family, 'Public Sans')"),Ze=wt("var(--fds-typography-emphasis-default-font-size, 16px)"),Je=wt("var(--fds-typography-emphasis-default-letter-spacing, 0px)"),Xe=wt("var(--fds-typography-emphasis-default-line-height, 150%)"),ti=wt("var(--fds-typography-emphasis-default-font-weight, 700)"),ei=wt("var(--fds-typography-emphasis-default-display, inline-block)"),ii=wt("var(--fds-typography-emphasis-large-font-family, 'Public Sans')"),ai=wt("var(--fds-typography-emphasis-large-font-size, 18px)"),oi=wt("var(--fds-typography-emphasis-large-letter-spacing, 0px)"),si=wt("var(--fds-typography-emphasis-large-line-height, 150%)"),ni=wt("var(--fds-typography-emphasis-large-font-weight, 700)"),ri=wt("var(--fds-typography-emphasis-large-display, inline-block)"),li=wt("var(--fds-typography-emphasis-micro-font-family, 'Public Sans')"),di=wt("var(--fds-typography-emphasis-micro-font-size, 12px)"),hi=wt("var(--fds-typography-emphasis-micro-letter-spacing, 0px)"),pi=wt("var(--fds-typography-emphasis-micro-line-height, 150%)"),ci=wt("var(--fds-typography-emphasis-micro-font-weight, 700)"),mi=wt("var(--fds-typography-emphasis-micro-display, inline-block)"),gi=wt("var(--fds-typography-emphasis-small-font-family, 'Public Sans')"),yi=wt("var(--fds-typography-emphasis-small-font-size, 14px)"),ui=wt("var(--fds-typography-emphasis-small-letter-spacing, 0px)"),fi=wt("var(--fds-typography-emphasis-small-line-height, 150%)"),bi=wt("var(--fds-typography-emphasis-small-font-weight, 700)"),vi=wt("var(--fds-typography-emphasis-small-display, inline-block)"),_i=wt("var(--fds-typography-heading-large-heading-3-font-family, 'Public Sans', 'PublicSans-Bold')"),wi=wt("var(--fds-typography-heading-large-heading-3-font-size, 40px)"),$i=wt("var(--fds-typography-heading-large-heading-3-letter-spacing, 0px)"),ki=wt("var(--fds-typography-heading-large-heading-3-line-height, 110%)"),xi=wt("var(--fds-typography-heading-large-heading-3-font-weight, 700)"),Si=wt("var(--fds-typography-heading-large-heading-3-display, inline-block)"),Ei=wt("var(--fds-typography-heading-large-heading-4-font-family, 'Public Sans', 'PublicSans-Bold')"),Ai=wt("var(--fds-typography-heading-large-heading-4-font-size, 32px)"),Mi=wt("var(--fds-typography-heading-large-heading-4-letter-spacing, 0px)"),Ti=wt("var(--fds-typography-heading-large-heading-4-line-height, 110%)"),Ci=wt("var(--fds-typography-heading-large-heading-4-font-weight, 700)"),Pi=wt("var(--fds-typography-heading-large-heading-4-display, inline-block)"),ji=wt("var(--fds-typography-heading-large-heading-5-font-family, 'Public Sans', 'PublicSans-Bold')"),Li=wt("var(--fds-typography-heading-large-heading-5-font-size, 28px)"),Ri=wt("var(--fds-typography-heading-large-heading-5-letter-spacing, 0px)"),Oi=wt("var(--fds-typography-heading-large-heading-5-line-height, 110%)"),zi=wt("var(--fds-typography-heading-large-heading-5-font-weight, 700)"),Ni=wt("var(--fds-typography-heading-large-heading-5-display, inline-block)"),Ui=wt("var(--fds-typography-heading-large-heading-6-font-family, 'Public Sans', 'PublicSans-Bold')"),Di=wt("var(--fds-typography-heading-large-heading-6-font-size, 20px)"),Ii=wt("var(--fds-typography-heading-large-heading-6-letter-spacing, 0px)"),Bi=wt("var(--fds-typography-heading-large-heading-6-line-height, 110%)"),Vi=wt("var(--fds-typography-heading-large-heading-6-font-weight, 700)"),Fi=wt("var(--fds-typography-heading-large-heading-6-display, inline-block)"),Hi=wt("var(--fds-typography-heading-large-heading-1-font-family, 'Public Sans', 'PublicSans-Bold')"),Wi=wt("var(--fds-typography-heading-large-heading-1-font-size, 64px)"),Ki=wt("var(--fds-typography-heading-large-heading-1-letter-spacing, 0px)"),Yi=wt("var(--fds-typography-heading-large-heading-1-line-height, 110%)"),Gi=wt("var(--fds-typography-heading-large-heading-1-font-weight, 700)"),qi=wt("var(--fds-typography-heading-large-heading-1-display, inline-block)"),Qi=wt("var(--fds-typography-heading-large-heading-2-font-family, 'Public Sans', 'PublicSans-Bold')"),Zi=wt("var(--fds-typography-heading-large-heading-2-font-size, 48px)"),Ji=wt("var(--fds-typography-heading-large-heading-2-letter-spacing, 0px)"),Xi=wt("var(--fds-typography-heading-large-heading-2-line-height, 110%)"),ta=wt("var(--fds-typography-heading-large-heading-2-font-weight, 700)"),ea=wt("var(--fds-typography-heading-large-heading-2-display, inline-block)"),ia=wt("var(--fds-typography-heading-small-heading-1-font-family, 'Public Sans', 'PublicSans-Bold')"),aa=wt("var(--fds-typography-heading-small-heading-1-font-size, 42px)"),oa=wt("var(--fds-typography-heading-small-heading-1-letter-spacing, 0px)"),sa=wt("var(--fds-typography-heading-small-heading-1-line-height, 110%)"),na=wt("var(--fds-typography-heading-small-heading-1-font-weight, 700)"),ra=wt("var(--fds-typography-heading-small-heading-1-display, inline-block)"),la=wt("var(--fds-typography-heading-small-heading-2-font-family, 'Public Sans', 'PublicSans-Bold')"),da=wt("var(--fds-typography-heading-small-heading-2-font-size, 32px)"),ha=wt("var(--fds-typography-heading-small-heading-2-letter-spacing, 0px)"),pa=wt("var(--fds-typography-heading-small-heading-2-line-height, 110%)"),ca=wt("var(--fds-typography-heading-small-heading-2-font-weight, 700)"),ma=wt("var(--fds-typography-heading-small-heading-2-display, inline-block)"),ga=wt("var(--fds-typography-heading-small-heading-3-font-family, 'Public Sans', 'PublicSans-Bold')"),ya=wt("var(--fds-typography-heading-small-heading-3-font-size, 28px)"),ua=wt("var(--fds-typography-heading-small-heading-3-letter-spacing, 0px)"),fa=wt("var(--fds-typography-heading-small-heading-3-line-height, 110%)"),ba=wt("var(--fds-typography-heading-small-heading-3-font-weight, 700)"),va=wt("var(--fds-typography-heading-small-heading-3-display, inline-block)"),_a=wt("var(--fds-typography-heading-small-heading-4-font-family, 'Public Sans', 'PublicSans-Bold')"),wa=wt("var(--fds-typography-heading-small-heading-4-font-size, 24px)"),$a=wt("var(--fds-typography-heading-small-heading-4-letter-spacing, 0px)"),ka=wt("var(--fds-typography-heading-small-heading-4-line-height, 110%)"),xa=wt("var(--fds-typography-heading-small-heading-4-font-weight, 700)"),Sa=wt("var(--fds-typography-heading-small-heading-4-display, inline-block)"),Ea=wt("var(--fds-typography-heading-small-heading-5-font-family, 'Public Sans', 'PublicSans-Bold')"),Aa=wt("var(--fds-typography-heading-small-heading-5-font-size, 18px)"),Ma=wt("var(--fds-typography-heading-small-heading-5-letter-spacing, 0px)"),Ta=wt("var(--fds-typography-heading-small-heading-5-line-height, 110%)"),Ca=wt("var(--fds-typography-heading-small-heading-5-font-weight, 700)"),Pa=wt("var(--fds-typography-heading-small-heading-5-display, inline-block)"),ja=wt("var(--fds-typography-heading-small-heading-6-font-family, 'Public Sans', 'PublicSans-Bold')"),La=wt("var(--fds-typography-heading-small-heading-6-font-size, 16px)"),Ra=wt("var(--fds-typography-heading-small-heading-6-letter-spacing, 0px)"),Oa=wt("var(--fds-typography-heading-small-heading-6-line-height, 110%)"),za=wt("var(--fds-typography-heading-small-heading-6-font-weight, 700)"),Na=wt("var(--fds-typography-heading-small-heading-6-display, inline-block)"),Ua=wt("var(--fds-typography-link-large-font-family, 'Public Sans')"),Da=wt("var(--fds-typography-link-large-font-size, 18px)"),Ia=wt("var(--fds-typography-link-large-letter-spacing, 0px)"),Ba=wt("var(--fds-typography-link-large-line-height, 150%)"),Va=wt("var(--fds-typography-link-large-font-weight, 400)"),Fa=wt("var(--fds-typography-link-large-text-decoration, underline)"),Ha=wt("var(--fds-typography-link-large-display, inline-block)"),Wa=wt("var(--fds-typography-link-micro-font-family, 'Public Sans')"),Ka=wt("var(--fds-typography-link-micro-font-size, 12px)"),Ya=wt("var(--fds-typography-link-micro-letter-spacing, 0px)"),Ga=wt("var(--fds-typography-link-micro-line-height, 150%)"),qa=wt("var(--fds-typography-link-micro-font-weight, 400)"),Qa=wt("var(--fds-typography-link-micro-text-decoration, underline)"),Za=wt("var(--fds-typography-link-micro-display, inline-block)"),Ja=wt("var(--fds-typography-link-small-font-family, 'Public Sans')"),Xa=wt("var(--fds-typography-link-small-font-size, 14px)"),to=wt("var(--fds-typography-link-small-letter-spacing, 0px)"),eo=wt("var(--fds-typography-link-small-line-height, 150%)"),io=wt("var(--fds-typography-link-small-font-weight, 400)"),ao=wt("var(--fds-typography-link-small-text-decoration, underline)"),oo=wt("var(--fds-typography-link-small-display, inline-block)"),so=wt("var(--fds-typography-link-default-font-family, 'Public Sans')"),no=wt("var(--fds-typography-link-default-font-size, 16px)"),ro=wt("var(--fds-typography-link-default-letter-spacing, 0px)"),lo=wt("var(--fds-typography-link-default-line-height, 150%)"),ho=wt("var(--fds-typography-link-default-font-weight, 400)"),po=wt("var(--fds-typography-link-default-text-decoration, underline)"),co=wt("var(--fds-typography-link-default-display, inline-block)"),mo=wt("var(--fds-typography-ui-helper-font-family, 'Public Sans', 'PublicSans-Regular')"),go=wt("var(--fds-typography-ui-helper-font-size, 15px)"),yo=wt("var(--fds-typography-ui-helper-letter-spacing, 0px)"),uo=wt("var(--fds-typography-ui-helper-line-height, 100%)"),fo=wt("var(--fds-typography-ui-helper-font-weight, 400)"),bo=wt("var(--fds-typography-ui-helper-display, inline-block)"),vo=wt("var(--fds-typography-ui-id-font-family, 'Roboto Mono')"),_o=wt("var(--fds-typography-ui-id-font-size, 13px)"),wo=wt("var(--fds-typography-ui-id-letter-spacing, 0px)"),$o=wt("var(--fds-typography-ui-id-line-height, 100%)"),ko=wt("var(--fds-typography-ui-id-font-weight, 700)"),xo=wt("var(--fds-typography-ui-id-display, inline-block)"),So=wt("var(--fds-typography-ui-label-font-family, 'Public Sans', 'PublicSans-Medium')"),Eo=wt("var(--fds-typography-ui-label-font-size, 16px)"),Ao=wt("var(--fds-typography-ui-label-letter-spacing, 0px)"),Mo=wt("var(--fds-typography-ui-label-line-height, 22px)"),To=wt("var(--fds-typography-ui-label-font-weight, 500)"),Co=wt("var(--fds-typography-ui-label-display, inline-block)"),Po=wt("var(--fds-typography-ui-placeholder-font-family, 'Public Sans', 'PublicSans-Medium')"),jo=wt("var(--fds-typography-ui-placeholder-font-size, 16px)"),Lo=wt("var(--fds-typography-ui-placeholder-letter-spacing, 0px)"),Ro=wt("var(--fds-typography-ui-placeholder-line-height, 100%)"),Oo=wt("var(--fds-typography-ui-placeholder-font-weight, 500)"),zo=wt("var(--fds-typography-ui-placeholder-display, inline-block)"),No=wt("var(--fds-typography-ui-tag-font-family, 'Public Sans', 'PublicSans-Bold')"),Uo=wt("var(--fds-typography-ui-tag-font-size, 16px)"),Do=wt("var(--fds-typography-ui-tag-letter-spacing, 0px)"),Io=wt("var(--fds-typography-ui-tag-line-height, 100%)"),Bo=wt("var(--fds-typography-ui-tag-font-weight, 700)"),Vo=wt("var(--fds-typography-ui-tag-display, inline-block)"),Fo=wt("var(--fds-color-brand-black, #000000)"),Ho=wt("var(--fds-color-brand-white, #ffffff)"),Wo=wt("var(--fds-color-danger-200, #e55636)"),Ko=wt("var(--fds-color-interactive-100, #90cefe)"),Yo=wt("var(--fds-color-interactive-200, #1777f8)"),Go=wt("var(--fds-color-neutral-50, #F6F6F6)"),qo=wt("var(--fds-color-neutral-100, #cdcdd7)"),Qo=wt("var(--fds-color-neutral-200, #9696aa)"),Zo=wt("var(--fds-color-text-300, #9696aa)"),Jo=wt("var(--fds-color-text-1000, #000000)");$t`
  .body-default-text {
    display: ${Pe};
    font-family: ${Ee};
    font-size: ${Ae};
    font-weight: ${Ce};
    letter-spacing: ${Me};
    line-height: ${Te};
  }
`,$t`
  .body-large-text {
    display: ${Ne};
    font-family: ${je};
    font-size: ${Le};
    font-weight: ${ze};
    letter-spacing: ${Re};
    line-height: ${Oe};
  }
`,$t`
  .body-micro-text {
    display: ${Fe};
    font-family: ${Ue};
    font-size: ${De};
    font-weight: ${Ve};
    letter-spacing: ${Ie};
    line-height: ${Be};
  }
`,$t`
  .body-small-text {
    display: ${qe};
    font-family: ${He};
    font-size: ${We};
    font-weight: ${Ge};
    letter-spacing: ${Ke};
    line-height: ${Ye};
  }
`,$t`
  .emphasis-default-text {
    display: ${ei};
    font-family: ${Qe};
    font-size: ${Ze};
    font-weight: ${ti};
    letter-spacing: ${Je};
    line-height: ${Xe};
  }
`,$t`
  .emphasis-large-text {
    display: ${ri};
    font-family: ${ii};
    font-size: ${ai};
    font-weight: ${ni};
    letter-spacing: ${oi};
    line-height: ${si};
  }
`,$t`
  .emphasis-micro-text {
    display: ${mi};
    font-family: ${li};
    font-size: ${di};
    font-weight: ${ci};
    letter-spacing: ${hi};
    line-height: ${pi};
  }
`,$t`
  .emphasis-small-text {
    display: ${vi};
    font-family: ${gi};
    font-size: ${yi};
    font-weight: ${bi};
    letter-spacing: ${ui};
    line-height: ${fi};
  }
`,$t`
  .heading-large-1-text {
    display: ${qi};
    font-family: ${Hi};
    font-size: ${Wi};
    font-weight: ${Gi};
    letter-spacing: ${Ki};
    line-height: ${Yi};
  }
`,$t`
  .heading-large-2-text {
    display: ${ea};
    font-family: ${Qi};
    font-size: ${Zi};
    font-weight: ${ta};
    letter-spacing: ${Ji};
    line-height: ${Xi};
  }
`,$t`
  .heading-large-3-text {
    display: ${Si};
    font-family: ${_i};
    font-size: ${wi};
    font-weight: ${xi};
    letter-spacing: ${$i};
    line-height: ${ki};
  }
`,$t`
  .heading-large-4-text {
    display: ${Pi};
    font-family: ${Ei};
    font-size: ${Ai};
    font-weight: ${Ci};
    letter-spacing: ${Mi};
    line-height: ${Ti};
  }
`,$t`
  .heading-large-5-text {
    display: ${Ni};
    font-family: ${ji};
    font-size: ${Li};
    font-weight: ${zi};
    letter-spacing: ${Ri};
    line-height: ${Oi};
  }
`,$t`
  .heading-large-6-text {
    display: ${Fi};
    font-family: ${Ui};
    font-size: ${Di};
    font-weight: ${Vi};
    letter-spacing: ${Ii};
    line-height: ${Bi};
  }
`,$t`
  .heading-small-1-text {
    display: ${ra};
    font-family: ${ia};
    font-size: ${aa};
    font-weight: ${na};
    letter-spacing: ${oa};
    line-height: ${sa};
  }
`,$t`
  .heading-small-2-text {
    display: ${ma};
    font-family: ${la};
    font-size: ${da};
    font-weight: ${ca};
    letter-spacing: ${ha};
    line-height: ${pa};
  }
`,$t`
  .heading-small-3-text {
    display: ${va};
    font-family: ${ga};
    font-size: ${ya};
    font-weight: ${ba};
    letter-spacing: ${ua};
    line-height: ${fa};
  }
`,$t`
  .heading-small-4-text {
    display: ${Sa};
    font-family: ${_a};
    font-size: ${wa};
    font-weight: ${xa};
    letter-spacing: ${$a};
    line-height: ${ka};
  }
`,$t`
  .heading-small-5-text {
    display: ${Pa};
    font-family: ${Ea};
    font-size: ${Aa};
    font-weight: ${Ca};
    letter-spacing: ${Ma};
    line-height: ${Ta};
  }
`,$t`
  .heading-small-6-text {
    display: ${Na};
    font-family: ${ja};
    font-size: ${La};
    font-weight: ${za};
    letter-spacing: ${Ra};
    line-height: ${Oa};
  }
`,$t`
  .link-default-text {
    display: ${co};
    font-family: ${so};
    font-size: ${no};
    font-weight: ${ho};
    letter-spacing: ${ro};
    line-height: ${lo};
    text-decoration: ${po};
  }
`,$t`
  .link-large-text {
    display: ${Ha};
    font-family: ${Ua};
    font-size: ${Da};
    font-weight: ${Va};
    letter-spacing: ${Ia};
    line-height: ${Ba};
    text-decoration: ${Fa};
  }
`,$t`
  .link-micro-text {
    display: ${Za};
    font-family: ${Wa};
    font-size: ${Ka};
    font-weight: ${qa};
    letter-spacing: ${Ya};
    line-height: ${Ga};
    text-decoration: ${Qa};
  }
`,$t`
  .link-small-text {
    display: ${oo};
    font-family: ${Ja};
    font-size: ${Xa};
    font-weight: ${io};
    letter-spacing: ${to};
    line-height: ${eo};
    text-decoration: ${ao};
  }
`,$t`
  .ui-helper-text {
    display: ${bo};
    font-family: ${mo};
    font-size: ${go};
    font-weight: ${fo};
    letter-spacing: ${yo};
    line-height: ${uo};
  }
`,$t`
  .ui-id-text {
    display: ${xo};
    font-family: ${vo};
    font-size: ${_o};
    font-weight: ${ko};
    letter-spacing: ${wo};
    line-height: ${$o};
  }
`;const Xo=$t`
  .ui-label-text {
    display: ${Co};
    font-family: ${So};
    font-size: ${Eo};
    font-weight: ${To};
    letter-spacing: ${Ao};
    line-height: ${Mo};
  }
`;$t`
  .ui-placeholder-text {
    display: ${zo};
    font-family: ${Po};
    font-size: ${jo};
    font-weight: ${Oo};
    letter-spacing: ${Lo};
    line-height: ${Ro};
  }
`,$t`
  .ui-tag-text {
    display: ${Vo};
    font-family: ${No};
    font-size: ${Uo};
    font-weight: ${Bo};
    letter-spacing: ${Do};
    line-height: ${Io};
  }
`
/**
   * @license
   * Copyright 2018 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */;const ts=(t,e)=>"method"===e.kind&&e.descriptor&&!("value"in e.descriptor)?{...e,finisher(i){i.createProperty(e.key,t)}}:{kind:"field",key:Symbol(),placement:"own",descriptor:{},originalKey:e.key,initializer(){"function"==typeof e.initializer&&(this[e.key]=e.initializer.call(this))},finisher(i){i.createProperty(e.key,t)}};
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */function es(t){return(e,i)=>void 0!==i?((t,e,i)=>{e.constructor.createProperty(i,t)})(t,e,i):ts(t,e)}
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
var is;null===(is=globalThis.HTMLSlotElement)||void 0===is||is.prototype.assignedElements;var as=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};class os extends CustomEvent{constructor(t){super("select",{detail:t,bubbles:!0,cancelable:!0,composed:!1})}}class ss extends $e{constructor(){super(),this.options=[],this.disabled=!1,this.error=!1,this.multiple=!1,this.required=!1,this.addEventListener("blur",()=>this.getButton().ariaExpanded="false"),this._internals=this.attachInternals()}firstUpdated(){this.tabIndex=0,this.setValidity(),this.multiple&&this.setMultipleHeaderContent(),this.setFormValue()}render(){const t=t=>ie`
      <li
        @click=${()=>this.handleSelect(t)}
        @keypress=${e=>this.handleKeypress(e,t)}
        class=${`ui-label-text option ${this.getOptionCssClass(t)}`}
        tabindex=${0}
        aria-selected=${this.value===t}
      >
        ${this.getLabel(t)}
      </li>
    `,e=t=>ie`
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
    `,i=ie`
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
    `,a=0===this.renderRoot.children.length;return ie`
      <div class="dropdown-wrapper">
        <button
          @click=${()=>{const t=this.getButton();t.ariaExpanded=(!("true"===t.ariaExpanded)).toString()}}
          ?disabled=${this.disabled}
          class=${`ui-label-text ${this.getButtonCssClass()}`}
          role="combobox"
          aria-controls="options-list"
          aria-expanded=${(t=>null!=t?t:oe)(a?"false":this.getButton().ariaExpanded)}
        >
          ${this.multiple?(()=>{const t=this.value,e=ie`<div>${this.placeholder||""}</div>`;if(null==t)return e;if(!Array.isArray(t))throw new Error("Selected options should be an array when multiple is true");return 0===t.length?e:ie`
        <div class="selected-options-container">
          <div class="selected-options">
            ${t.map(t=>ie` <span class="selected-tag">${this.getLabel(t)}</span> `)}
          </div>
          <span class="overflow-counter"></span>
        </div>
      `})():(()=>{var t;return ie` <div>${null!==(t=this.getLabel(this.value))&&void 0!==t?t:this.placeholder}</div> `})()}
          <fds-icon icon="chevron-up"></fds-icon>
          <fds-icon icon="chevron-down"></fds-icon>
        </button>
        ${i}
      </div>
    `}setMultipleHeaderContent(){const t=this.renderRoot.querySelector(".selected-options-container"),e=this.renderRoot.querySelector(".selected-options"),i=this.renderRoot.querySelector(".overflow-counter");if(!t||!e||!i)return;const a=Array.from(e.querySelectorAll(".selected-tag"));let o=0;const s=t.clientWidth-30;let n=0;a.forEach(t=>{const e=t;n+=e.offsetWidth;const i=e.querySelector("fds-icon");i&&(n+=parseInt(i.size.value)),n>s?(e.classList.add("hidden"),o++):e.classList.remove("hidden")}),o>0?(i.classList.remove("hidden"),i.textContent=`+${o}`):(i.textContent="",i.classList.add("hidden"))}updated(){this.setMultipleHeaderContent()}handleKeypress(t,e){"Enter"===t.key&&this.handleSelect(e)}getButton(){const t=this.renderRoot.querySelector("button");if(null===t)throw new Error("Button element not found");return t}handleSelect(t){this.getButton().ariaExpanded="false",this.value=t,this.setValidity(),this.setFormValue(),this.dispatchEvent(new os(t))}handleMultiSelect(t){const e=this.getValues();this.value=e.length>0?e:void 0,this.setValidity(),this.setFormValue(),this.dispatchEvent(new os(t))}getLabel(t){if(!t)return null;if(Array.isArray(t)){if(0===t.length)return null;t=t[0]}const e=ie`<span class="label">${t.label}</span>`;return t.icon?ie`<span class="icon-label"><fds-icon .icon=${t.icon}></fds-icon>${e}</span>`:e}getValues(){var t;const e=t=>this.options.find(e=>e.label===t);let i=[];if(this.multiple){const t=this.renderRoot.querySelectorAll("fds-checkbox");i=Array.from(t).filter(t=>t.checked).map(t=>{if(null===t.labels||null===t.labels[0].textContent)return;const i=t.labels[0].textContent.trim();return e(i)}).filter(t=>void 0!==t)}else{const a=this.renderRoot.querySelectorAll("li"),o=Array.from(a).find(t=>"true"===t.getAttribute("aria-selected"));if(void 0!==o){const a=null===(t=o.textContent)||void 0===t?void 0:t.trim();if(void 0!==a){const t=e(a);i=t?[t]:[]}}}return structuredClone(i)}getButtonCssClass(){return this.error?"error":!this.value&&this.placeholder?"placeholder":""}getOptionCssClass(t){return this.value===t?"selected":""}checkValidity(){return this._internals.checkValidity()}reportValidity(){return this._internals.reportValidity()}get labels(){return this._internals.labels}get validity(){return this._internals.validity}get validationMessage(){return this._internals.validationMessage}setValidity(){const t=!!this.required&&void 0===this.value;this._internals.setValidity({valueMissing:t,customError:this.error},"Invalid state")}setFormValue(){const t=this.name;if(void 0!==t){const e=new FormData;this.getValues().forEach(i=>{i.value&&e.append(t,i.value.toString())}),this._internals.setFormValue(e)}}}ss.formAssociated=!0,ss.shadowRootOptions={...$e.shadowRootOptions,delegatesFocus:!0},ss.styles=[Xo,$t`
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

        background-color: ${Ho};
        border: 1px solid ${Qo};
      }

      button:disabled {
        cursor: default;
        background-color: ${Go};
        color: ${Zo};
      }

      button:disabled .chevron {
        color: ${Zo};
      }

      button.placeholder {
        color: ${Zo};
      }

      button.error {
        color: ${Wo};
        border: 3px solid ${Wo};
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
        background: ${qo};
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
        box-shadow: ${Se};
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
        color: ${Jo};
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

        background-color: ${Ho};
        border-bottom: 1px solid ${Qo};

        &.option-multiple {
          cursor: pointer;
          gap: 10px;
          flex-wrap: nowrap;
        }
      }

      .option:hover {
        /* TODO: what color? */
        background-color: ${Ko};
      }

      .option.selected {
        /* TODO: what color? */
        background-color: ${Yo};
      }
    `],as([es({type:Array})],ss.prototype,"options",void 0),as([es({type:Boolean})],ss.prototype,"disabled",void 0),as([es({type:Boolean})],ss.prototype,"error",void 0),as([es()],ss.prototype,"placeholder",void 0),as([es({type:Object})],ss.prototype,"value",void 0),as([es({type:Boolean})],ss.prototype,"multiple",void 0),as([es({type:Boolean})],ss.prototype,"required",void 0),as([es()],ss.prototype,"name",void 0);
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */
const ns=(t,e,i=[])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",t);return Object.keys(e).forEach(t=>{a.setAttribute(t,String(e[t]))}),i.length&&i.forEach(t=>{const e=ns(...t);a.appendChild(e)}),a};
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */
const rs={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */var ls=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};const ds={"alert-circle":["svg",rs,[["circle",{cx:"12",cy:"12",r:"10"}],["line",{x1:"12",x2:"12",y1:"8",y2:"12"}],["line",{x1:"12",x2:"12.01",y1:"16",y2:"16"}]]],"alert-triangle":["svg",rs,[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"}],["path",{d:"M12 9v4"}],["path",{d:"M12 17h.01"}]]],"chevron-down":["svg",rs,[["path",{d:"m6 9 6 6 6-6"}]]],"chevron-right":["svg",rs,[["path",{d:"m9 18 6-6-6-6"}]]],"chevron-up":["svg",rs,[["path",{d:"m18 15-6-6-6 6"}]]],menu:["svg",rs,[["line",{x1:"4",x2:"20",y1:"12",y2:"12"}],["line",{x1:"4",x2:"20",y1:"6",y2:"6"}],["line",{x1:"4",x2:"20",y1:"18",y2:"18"}]]],pencil:["svg",rs,[["path",{d:"M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z"}],["path",{d:"m15 5 4 4"}]]],plus:["svg",rs,[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]]],"plus-circle":["svg",rs,[["circle",{cx:"12",cy:"12",r:"10"}],["path",{d:"M8 12h8"}],["path",{d:"M12 8v8"}]]],"trash-2":["svg",rs,[["path",{d:"M3 6h18"}],["path",{d:"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"}],["path",{d:"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"}],["line",{x1:"10",x2:"10",y1:"11",y2:"17"}],["line",{x1:"14",x2:"14",y1:"11",y2:"17"}]]],x:["svg",rs,[["path",{d:"M18 6 6 18"}],["path",{d:"m6 6 12 12"}]]],settings:["svg",rs,[["path",{d:"M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"}],["circle",{cx:"12",cy:"12",r:"3"}]]],"check-circle":["svg",rs,[["path",{d:"M21.801 10A10 10 0 1 1 17 3.335"}],["path",{d:"m9 11 3 3L22 4"}]]],"chevrons-left-right-ellipsis":["svg",rs,[["path",{d:"m18 8 4 4-4 4"}],["path",{d:"m6 8-4 4 4 4"}],["path",{d:"M8 12h.01"}],["path",{d:"M12 12h.01"}],["path",{d:"M16 12h.01"}]]],"message-circle":["svg",rs,[["path",{d:"M7.9 20A9 9 0 1 0 4 16.1L2 22Z"}]]]};class hs extends $e{constructor(){super(...arguments),this.size=C}render(){if(!this.icon||!ds[this.icon])return console.error(`invalid icon: '${this.icon}'`),null;const t=(([t,e,i])=>ns(t,e,i))(ds[this.icon]);return t.setAttribute("width",this.size.value),t.setAttribute("height",this.size.value),t}}hs.styles=$t`
    :host {
      display: inline-flex;
    }
  `,ls([es()],hs.prototype,"size",void 0),ls([es()],hs.prototype,"icon",void 0),customElements.define("fds-icon",hs);var ps=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};class cs extends $e{constructor(){super(),this.label="",this.disabled=!1,this.checked=!1,this.value="on",this._internals=this.attachInternals(),this.addEventListener("click",t=>{var e;if(t.target===this){t.preventDefault(),t.stopPropagation();const i=null===(e=this.shadowRoot)||void 0===e?void 0:e.getElementById("checkbox");i&&i.click()}})}firstUpdated(){this.tabIndex=0,this.setValidity()}render(){return ie`
      <input
        type="checkbox"
        id="checkbox"
        .disabled=${this.disabled}
        .checked="${this.checked}"
        .value="${this.value}"
        @change=${this.handleSelect}
        @click=${t=>{t.stopPropagation()}}
      />
      ${this.label&&ie`<label for="checkbox" class="ui-label-text">${this.label}</label>`}
    `}handleSelect(){this.disabled||(this.checked=!this.checked,this.setValidity(),this.setFormValue(),setTimeout(()=>{this.dispatchEvent(new CustomEvent("select",{detail:this.checked}))}))}checkValidity(){return this._internals.checkValidity()}reportValidity(){return this._internals.reportValidity()}get validity(){return this._internals.validity}get labels(){return this._internals.labels}get validationMessage(){return this._internals.validationMessage}setValidity(){var t;const e=null===(t=this.shadowRoot)||void 0===t?void 0:t.getElementById("checkbox");this._internals.setValidity(e.validity,e.validationMessage,e)}setFormValue(){if(this.checked){void 0!==this.name&&this._internals.setFormValue(this.value.toString())}else this._internals.setFormValue(null)}}cs.formAssociated=!0,cs.shadowRootOptions={...$e.shadowRootOptions,delegatesFocus:!0},cs.styles=[Xo,$t`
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
        border: 2px solid ${Fo};
        border-radius: ${xe};
      }

      #checkbox:checked::before {
        border-color: ${Yo};
        background-image: url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAiIGhlaWdodD0iOCIgdmlld0JveD0iMCAwIDEwIDgiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxwYXRoIGQ9Ik0zLjM4Nzc2IDcuNDAzM0wwLjE0NjA2NiA0LjE2MTYxQy0wLjA0ODY4ODcgMy45NjY4NSAtMC4wNDg2ODg3IDMuNjUxMDggMC4xNDYwNjYgMy40NTYzMUwwLjg1MTM0OSAyLjc1MUMxLjA0NjEgMi41NTYyMyAxLjM2MTkgMi41NTYyMyAxLjU1NjY1IDIuNzUxTDMuNzQwNDEgNC45MzQ3NEw4LjQxNzc4IDAuMjU3Mzk0QzguNjEyNTQgMC4wNjI2Mzk0IDguOTI4MzMgMC4wNjI2Mzk0IDkuMTIzMDggMC4yNTczOTRMOS44MjgzNyAwLjk2MjY5NkMxMC4wMjMxIDEuMTU3NDUgMTAuMDIzMSAxLjQ3MzIyIDkuODI4MzcgMS42NjhMNC4wOTMwNiA3LjQwMzMyQzMuODk4MjkgNy41OTgwOCAzLjU4MjUxIDcuNTk4MDggMy4zODc3NiA3LjQwMzNWNy40MDMzWiIgZmlsbD0id2hpdGUiLz4KPC9zdmc+Cg==');
        background-color: ${Yo};
        background-repeat: no-repeat;
        background-position: center;
      }

      #checkbox:disabled::before,
      #checkbox:disabled + label {
        cursor: default;
        color: ${Zo};
      }

      #checkbox:disabled::before {
        border-color: ${Zo};
      }

      #checkbox:disabled#checkbox:checked::before {
        background-color: ${Zo};
      }
    `],ps([es()],cs.prototype,"label",void 0),ps([es({type:Boolean})],cs.prototype,"disabled",void 0),ps([es({type:Boolean})],cs.prototype,"checked",void 0),ps([es()],cs.prototype,"value",void 0),ps([es()],cs.prototype,"name",void 0),customElements.define("fds-checkbox",cs),customElements.define("fds-dropdown",ss);const ms={initialize(){y.apply(this);const t=this._getOptionValues();customElements.whenDefined("fds-dropdown").then(()=>{const e=document.createElement("fds-dropdown");e.options=this._optionValuesToFdsDropdownOptions(t),e.value=this._optionValuesToFdsDropdownOptions(t.filter(t=>t.selected)),e.multiple=!0,e.setAttribute("id",this.el[0].id),this.el[0].name&&e.setAttribute("name",this.el[0].name),this.el.replaceWith(e)})},_getOptionValues(){return this.$("option").toArray().map(t=>{if(null===t.textContent)throw new Error("Option element does not have text content");const e=t.textContent.trim();if(""!==e)return{label:e,value:t.value,selected:""===t.getAttribute("selected")}}).filter(t=>void 0!==t)},_optionValuesToFdsDropdownOptions:t=>t.map(t=>({label:t.label,value:t.value}))};ckan.module("digitraffic_core_multi_select",ms);const gs={initialize(){y.apply(this),this._kindSelect().on("change",this._showPersonFields),this._showPersonFields()},_kindSelect(){return this.el.find('select[name="contact_point_type"]')},_showPersonFields(){const t="http://www.w3.org/2006/vcard/ns#Individual"===this._kindSelect().val();this.el.find("[data-person-only]").toggleClass("d-none",!t)}};ckan.module("organization-contact-form",gs);const ys={_organizationId:"",_contactsUrls:{},_loads:0,initialize(){y.apply(this);const t=this.el[0];if(!document.body.contains(t))return;this._organizationId=t.dataset.organizationId??"",this._contactsUrls=JSON.parse(t.dataset.contactsUrls??"{}");const e=this._ownerSelect();0!==e.length&&(this._loadContactsOf(String(e.val()??"")),e.on("change",()=>{this._loadContactsOf(String(e.val()??""))}),document.addEventListener("visibilitychange",()=>{"visible"===document.visibilityState&&this._loadContactsOf(this._organizationId)}))},_ownerSelect:()=>$('select[name="owner_org"]'),async _loadContactsOf(t){const e=this.el[0],i=e.dataset.contactsApi,a=++this._loads;if(t!==this._organizationId){const i=e.querySelector('option[value=""]');e.replaceChildren(...i?[i]:[]),this._organizationId=t,this.el.closest(".form-group").find("[data-organization-contact-none]").addClass("d-none")}if(i&&t&&document.body.contains(e))try{const e=await fetch(`${i}?organization_id=${encodeURIComponent(t)}`,{credentials:"same-origin"}),o=e.ok?await e.json():null;o?.success&&a===this._loads&&this._showContacts(o.result)}catch{}},_showContacts(t){const e=this.el[0],i=e.value,a=e.querySelector('option[value=""]');e.replaceChildren(...a?[a]:[],...t.map(t=>new Option((t=>t.affiliation_title?`${t.fn}, ${t.affiliation_title} <${t.has_email}>`:`${t.fn} <${t.has_email}>`)(t),t.id))),e.value=t.some(t=>t.id===i)?i:"",this._showNoContactsNotice()},_showNoContactsNotice(){const t=this.el.closest(".form-group").find("[data-organization-contact-none]"),e=t.find("[data-organization-contact-manage]"),i=null!==this.el[0].querySelector('option:not([value=""])');t.toggleClass("d-none",i||!this._organizationId);const a=this._contactsUrls[this._organizationId];e.toggleClass("d-none",!a),e.attr("href",a??"#")}};ckan.module("organization-contact-select",ys);const us={START_TIMESTAMP_TZ_CSS_QUERY:"#field-start_timestamp-tz",END_TIMESTAMP_TZ_CSS_QUERY:"#field-end_timestamp-tz",initialize(){y.apply(this);const t=this._getStartTimestampTZ(),e=this._getEndTimestampTZ();this._moveToEnd(t),t.find(this.START_TIMESTAMP_TZ_CSS_QUERY).on("change",t=>{const i=t.target.value;e.find(this.END_TIMESTAMP_TZ_CSS_QUERY).val(i)}),e.hide(),this._showNecessityLabels()},_getStartTimestampTZ(){return this.$(".datetime-row").find(".datetime-field").has(this.START_TIMESTAMP_TZ_CSS_QUERY)},_getEndTimestampTZ(){return this.$(".datetime-row").find(".datetime-field").has(this.END_TIMESTAMP_TZ_CSS_QUERY)},_moveToEnd(t){t.appendTo(this.el)},_showNecessityLabels(){const t=this.$(".hide-necessity");t.length&&t.removeClass("hide-necessity")}};ckan.module("digitraffic_core_temporal_coverage",us);
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
const fs=1;let bs=class{constructor(t){}get _$AU(){return this._$AM._$AU}_$AT(t,e,i){this._$Ct=t,this._$AM=e,this._$Ci=i}_$AS(t,e){return this.update(t,e)}update(t,e){return this.render(...e)}};
/**
   * @license
   * Copyright 2018 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */const vs="important",_s=" !"+vs,ws=(t=>(...e)=>({_$litDirective$:t,values:e}))(class extends bs{constructor(t){var e;if(super(t),t.type!==fs||"style"!==t.name||(null===(e=t.strings)||void 0===e?void 0:e.length)>2)throw Error("The `styleMap` directive must be used in the `style` attribute and must be the only part in the attribute.")}render(t){return Object.keys(t).reduce((e,i)=>{const a=t[i];return null==a?e:e+`${i=i.includes("-")?i:i.replace(/(?:^(webkit|moz|ms|o)|)(?=[A-Z])/g,"-$&").toLowerCase()}:${a};`},"")}update(t,[e]){const{style:i}=t.element;if(void 0===this.ht){this.ht=new Set;for(const t in e)this.ht.add(t);return this.render(e)}this.ht.forEach(t=>{null==e[t]&&(this.ht.delete(t),t.includes("-")?i.removeProperty(t):i[t]="")});for(const t in e){const a=e[t];if(null!=a){this.ht.add(t);const e="string"==typeof a&&a.endsWith(_s);t.includes("-")||e?i.setProperty(t,e?a.slice(0,-11):a,e?vs:""):i[t]=a}}return ae}});var $s,ks,xs=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};!function(t){t.primary="primary",t.secondary="secondary"}($s||($s={})),function(t){t.left="left",t.right="right"}(ks||(ks={}));class Ss extends $e{constructor(){super(...arguments),this.variant=$s.primary,this.items=[],this.verticalMenuNavText="",this.verticalMenuThreshold=768,this._open=!1}connectedCallback(){super.connectedCallback(),kt(this.shadowRoot,[Ss.cssVariables,Xo,Ss.collapsedNavigationStyles,this.desktopStyles()])}render(){const t=this.items.filter(t=>t.position===ks.right),e=this.items.filter(t=>t.position!==ks.right);return ie` <div class="navigation-wrapper">
      <div class="navigation navigation--${this.variant} ui-label-text">
        ${this.variant===$s.primary?ie` <div class="navigation__header">
              <slot></slot>
            </div>`:oe}
        <ul class="navigation__body ${this._open?"navigation__open":""}">
          ${e.map(t=>this.renderItem(t)).concat(t.map((t,e)=>this.renderItem(t,0===e?"item__first-right":"")))}
        </ul>
        <div class="navigation__button-wrapper">${this.renderNavigationButton()}</div>
      </div>
    </div>`}renderNavigationButton(){let t;switch(this.variant){case $s.primary:t=this._open?ie`<fds-icon icon="chevron-up"></fds-icon>`:ie`<fds-icon icon="chevron-down"></fds-icon>`;break;case $s.secondary:t=ie`<fds-icon icon="menu"></fds-icon>`}return ie`
      <button
        class="navigation__button navigation__button--${this.variant}"
        type="button"
        @click=${this.handleNavigationClick}
      >
        <span class="navigation__label ui-label-text">${this.verticalMenuNavText}</span>
        ${t}
      </button>
    `}handleNavigationClick(){this._open=!this._open}renderItem(t,e=""){var i;const a=null!==(i=t.verticalMenuOrder)&&void 0!==i?i:0;return ie` <li
      @click=${()=>this.handleSelect(t)}
      class="item ${this.selected===t?"item--active":""} ${e}"
      style=${ws({order:a})}
    >
      <div class="item__label">
        ${t.icon&&ie`<fds-icon class="item__icon" .icon="${t.icon}"></fds-icon>`}
        <span>${t.label}</span>
      </div>
    </li>`}handleSelect(t){this.selected=t,this.dispatchEvent(new CustomEvent("select",{detail:t}))}desktopStyles(){return $t`
      @container navigation-wrapper (min-width: ${wt(this.verticalMenuThreshold)}px) {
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
          border-bottom: var(--element-vertical-padding--primary) solid ${Ho};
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
    `}}Ss.cssVariables=$t`
    :host {
      --element-vertical-padding--primary: 9px;
      --element-vertical-padding--secondary: 16px;
      --element-horizontal-padding--primary: 20px;
      --item-border-bottom-width--secondary: 3px;
    }
  `,Ss.collapsedNavigationStyles=$t`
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
      background-color: ${Fo};
      color: ${Ho};
    }

    .navigation--primary .item:hover {
      color: ${Zo};
    }

    .navigation--primary .navigation__open .item--active .item__label:after {
      content: '';
      position: relative;
      align-self: center;
      height: 0;
      margin-left: auto;
      border-top: 6px solid transparent;
      border-bottom: 6px solid transparent;
      border-right: var(--element-vertical-padding--primary) solid ${Ho};
    }

    .navigation--secondary {
      background-color: ${Ho};
      border-bottom: 1px solid ${Fo};
    }

    .navigation--secondary .item {
      border-bottom: 1px solid ${qo};
    }

    .navigation--secondary .item:hover {
      color: ${Zo};
    }

    .navigation__open {
      height: auto;
      width: 100%;
      visibility: visible;
      opacity: 1;
      overflow-y: visible;
      margin-left: 0;
      margin-top: 0;

      border-top: 1px solid ${qo};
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
      background-color: ${Fo};
      color: ${Ho};
      padding: var(--element-vertical-padding--primary);
    }

    .navigation__button--primary:hover {
      color: ${Zo};
    }

    .navigation__button--secondary {
      background-color: ${Ho};
      color: ${Fo};
      padding: var(--element-vertical-padding--secondary);
    }

    .navigation__button--secondary:hover {
      color: ${Zo};
    }

    .navigation__label {
      margin-right: 10px;
    }
  `,Ss.styles=[Ss.cssVariables,Xo,Ss.collapsedNavigationStyles],xs([es()],Ss.prototype,"variant",void 0),xs([es()],Ss.prototype,"items",void 0),xs([es()],Ss.prototype,"selected",void 0),xs([es({attribute:"vertical-menu-nav-text"})],Ss.prototype,"verticalMenuNavText",void 0),xs([es({type:Number,attribute:"vertical-menu-threshold"})],Ss.prototype,"verticalMenuThreshold",void 0),xs([function(t){return es({...t,state:!0})}()],Ss.prototype,"_open",void 0),customElements.define("fds-navigation",Ss);const Es={initialize:function(){const t={label:"Digitraffic",value:"digitraffic",url:"https://www.digitraffic.fi/"},e=[{label:"Liikennetilanne",value:"liikennetilanne",url:"https://liikennetilanne.fintraffic.fi/"},{label:"Palauteväylä",value:"palautevayla",url:"https://www.palautevayla.fi/aspa?lang=fi"},{label:"Junalähdöt",value:"junalahdot",url:"https://junalahdot.fintraffic.fi/"},{label:"Fintraffic Mobiili",value:"fintraffic-mobiili",url:"https://www.fintraffic.fi/fi/mobiili"},{label:"Fintraffic Matka",value:"fintraffic-matka",url:"https://matka.fintraffic.fi/"},{label:"Fintraffic Sky",value:"fintraffic-sky",url:"https://sky.fintraffic.fi/"},t,{label:"Digitransit",value:"digitransit",url:"https://digitransit.fi/"},{label:"NAP",value:"nap",url:"https://finap.fi/#/"}];customElements.whenDefined("fds-navigation").then(()=>{const i=document.createElement("fds-navigation");i.setAttribute("vertical-menu-threshold","1225"),i.innerHTML='\n      <a href="https://www.fintraffic.fi/fi">\n              <svg viewBox="0 0 253 42" style="height: 18px">\n                  <use href="/assets/fintraffic_horizontal_white.svg#fintraffic_horizontal_white"></use>\n              </svg>\n          </a>';i.variant=$s.primary,i.items=e,i.selected=t,i.verticalMenuNavText="Services",i.addEventListener("select",e=>{const i=e.detail;window.open(i.url,"_blank"),e.target instanceof Ss&&(e.target.selected=t)}),this.el.replaceWith(i)})}};ckan.module("digitraffic_core_top_navigation",Es);const As={...u(),_getMenuController:()=>$("#user-action-select"),_getMenu:()=>$("#user-action-list")};ckan.module("digitraffic_core_user_actions",As),document.addEventListener("shown.bs.popover",function(t){if(!t?.target)return void console.warn("Popover shown event has no target");const e=t.target.getAttribute("aria-describedby"),a=document.getElementById(e),o=i.Popover.getInstance(a);$(a).find(".popover-close-button").on("click",()=>{o?.hide()})}),jQuery(function(){$(".js-disabled").removeClass("js-disabled"),g({icons:{ExternalLink:d,User:m,Menu:c,Globe:h,ChevronDown:r,ChevronUp:l,Mail:p}})})}(bootstrap);
