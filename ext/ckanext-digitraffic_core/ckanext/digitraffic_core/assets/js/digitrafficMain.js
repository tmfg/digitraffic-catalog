!function(t){"use strict";function e(t){var e=Object.create(null);return t&&Object.keys(t).forEach(function(i){if("default"!==i){var a=Object.getOwnPropertyDescriptor(t,i);Object.defineProperty(e,i,a.get?a:{enumerable:!0,get:function(){return t[i]}})}}),e.default=t,Object.freeze(e)}var i=e(t);
/**
   * @license lucide v1.14.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */const a={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"},o=([t,e,i])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",t);return Object.keys(e).forEach(t=>{a.setAttribute(t,String(e[t]))}),i?.length&&i.forEach(t=>{const e=o(t);a.appendChild(e)}),a},s=t=>"string"==typeof t?t:t&&t.class?t.class&&"string"==typeof t.class?t.class.split(" "):t.class&&Array.isArray(t.class)?t.class:"":"",n=(t,{nameAttr:e,icons:i,attrs:n})=>{const r=t.getAttribute(e);if(null==r)return;const l=i[(t=>{const e=(t=>t.replace(/^([A-Z])|[\s-_]+(\w)/g,(t,e,i)=>i?i.toUpperCase():e.toLowerCase()))(t);return e.charAt(0).toUpperCase()+e.slice(1)})(r)];if(!l)return console.warn(`${t.outerHTML} icon name was not found in the provided icons object.`);const d=(t=>Array.from(t.attributes).reduce((t,e)=>(t[e.name]=e.value,t),{}))(t),h=(t=>{for(const e in t)if(e.startsWith("aria-")||"role"===e||"title"===e)return!0;return!1})(d)?{}:{"aria-hidden":"true"},p={...a,"data-lucide":r,...h,...n,...d},c=((...t)=>t.filter((t,e,i)=>Boolean(t)&&""!==t.trim()&&i.indexOf(t)===e).join(" ").trim())("lucide",`lucide-${r}`,...s(d),...s(n));c&&Object.assign(p,{class:c});const g=((t,e={})=>{const i={...a,...e};return o(["svg",i,t])})(l,p);return t.parentNode?.replaceChild(g,t)},r=[["path",{d:"m6 9 6 6 6-6"}]],l=[["path",{d:"m18 15-6-6-6 6"}]],d=[["path",{d:"M15 3h6v6"}],["path",{d:"M10 14 21 3"}],["path",{d:"M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"}]],h=[["circle",{cx:"12",cy:"12",r:"10"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"}],["path",{d:"M2 12h20"}]],p=[["path",{d:"m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"}],["rect",{x:"2",y:"4",width:"20",height:"16",rx:"2"}]],c=[["path",{d:"M4 5h16"}],["path",{d:"M4 12h16"}],["path",{d:"M4 19h16"}]],g=[["path",{d:"M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"}],["circle",{cx:"12",cy:"7",r:"4"}]],u=({icons:t={},nameAttr:e="data-lucide",attrs:i={},root:a=document,inTemplates:o}={})=>{if(!Object.values(t).length)throw new Error("Please provide an icons object.\nIf you want to use all the icons you can import it like:\n `import { createIcons, icons } from 'lucide';\nlucide.createIcons({icons});`");if(void 0===a)throw new Error("`createIcons()` only works in a browser environment.");if(Array.from(a.querySelectorAll(`[${e}]`)).forEach(a=>n(a,{nameAttr:e,icons:t,attrs:i})),o){Array.from(a.querySelectorAll("template")).forEach(a=>u({icons:t,nameAttr:e,attrs:i,root:a.content,inTemplates:o}))}if("data-lucide"===e){const e=a.querySelectorAll("[icon-name]");e.length>0&&(console.warn("[Lucide] Some icons were found with the now deprecated icon-name attribute. These will still be replaced for backwards compatibility, but will no longer be supported in v1.0 and you should switch to data-lucide"),Array.from(e).forEach(e=>n(e,{nameAttr:"icon-name",icons:t,attrs:i})))}};
/**
   * @license lucide v1.14.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */function y(){$.proxyAll(this,/^_/)}const f=()=>({initialize(){y.apply(this),this._getMenuController().on("click",this._onMenuControllerClick),this._getMenuController().on("keydown",this._onMenuControllerKeyDown),this._getMenu().on("keydown",this._onMenuKeyDown)},_onMenuControllerClick(t){this._getMenuController().has(t.target)&&this._toggleList()},_onMenuControllerKeyDown(t){if(this._getMenuController().has(t.target)){const{key:e}=t;switch(e){case" ":case"Enter":t.preventDefault(),t.stopPropagation(),this._toggleList();break;case"ArrowDown":t.preventDefault(),t.stopPropagation(),this._focus("first")}}},_onMenuKeyDown(t){if(this._getMenuController().is(":visible")&&this._getMenu().has(t.target)){const{key:e}=t;switch(e){case"Escape":t.preventDefault(),t.stopPropagation(),this._closeList(),this._focus("menuController");break;case"ArrowDown":$(t.target).is("select")||(t.preventDefault(),t.stopPropagation(),this._focus("next"));break;case"ArrowUp":$(t.target).is("select")||(t.preventDefault(),t.stopPropagation(),this._focus("previous"))}}},_expandedClass:"expanded",_focus(t){let e;const i=this.el.find(":focus")[0],a=!!i&&!!this._getMenu().has(i),o=a&&this._getMenu().find("a:last")[0]===i,s=a&&this._getMenu().find("a:first")[0]===i;switch(t){case"first":e=this._getMenu().find("a:first");break;case"menuController":e=this._getMenuController();break;case"next":if(a){if(o)return;{const t=this._getMenu().find("a");e=t.filter(e=>e>0&&t[e-1]===i)}}else e=this._getMenu().find("a:first");break;case"previous":if(a){if(s)return;{const t=this._getMenu().find("a");e=t.filter(e=>e<t.length-1&&t[e+1]===i)}}else e=this._getMenu().find("a:first")}e.trigger("focus")},_toggleList(){this._isMenuOpen()?(this._closeList(),this._focus("menuController")):(this._openList(),this._focus("first"))},_isMenuOpen(){return this._getMenu().hasClass(this._expandedClass)},_closeList(){const t=this._getMenuController();this._getMenu().removeClass(this._expandedClass),t.attr("aria-expanded","false")},_openList(){const t=this._getMenuController();this._getMenu().addClass(this._expandedClass),t.attr("aria-expanded","true")},_getMenuController(){throw Error("No controller")},_getMenu(){throw Error("No menu")}}),m={...f(),_getMenuController:()=>$("#app-nav-hamburger-button"),_getMenu:()=>$("#nav-interactions-wrapper")};ckan.module("digitraffic_core_app_navigation",m);const v={name:"fds-size-3",value:"24px"},b=class{get shadowRoot(){return this.__host.__shadowRoot}constructor(t){this.ariaActiveDescendantElement=null,this.ariaAtomic="",this.ariaAutoComplete="",this.ariaBrailleLabel="",this.ariaBrailleRoleDescription="",this.ariaBusy="",this.ariaChecked="",this.ariaColCount="",this.ariaColIndex="",this.ariaColIndexText="",this.ariaColSpan="",this.ariaControlsElements=null,this.ariaCurrent="",this.ariaDescribedByElements=null,this.ariaDescription="",this.ariaDetailsElements=null,this.ariaDisabled="",this.ariaErrorMessageElements=null,this.ariaExpanded="",this.ariaFlowToElements=null,this.ariaHasPopup="",this.ariaHidden="",this.ariaInvalid="",this.ariaKeyShortcuts="",this.ariaLabel="",this.ariaLabelledByElements=null,this.ariaLevel="",this.ariaLive="",this.ariaModal="",this.ariaMultiLine="",this.ariaMultiSelectable="",this.ariaOrientation="",this.ariaOwnsElements=null,this.ariaPlaceholder="",this.ariaPosInSet="",this.ariaPressed="",this.ariaReadOnly="",this.ariaRelevant="",this.ariaRequired="",this.ariaRoleDescription="",this.ariaRowCount="",this.ariaRowIndex="",this.ariaRowIndexText="",this.ariaRowSpan="",this.ariaSelected="",this.ariaSetSize="",this.ariaSort="",this.ariaValueMax="",this.ariaValueMin="",this.ariaValueNow="",this.ariaValueText="",this.role="",this.form=null,this.labels=[],this.states=new Set,this.validationMessage="",this.validity={},this.willValidate=!0,this.__host=t}checkValidity(){return console.warn("`ElementInternals.checkValidity()` was called on the server.This method always returns true."),!0}reportValidity(){return!0}setFormValue(){}setValidity(){}};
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
var _,w,x,E,k,A,S,M,C,T,P,O,z=function(t,e,i,a,o){if("m"===a)throw new TypeError("Private method is not writable");if("a"===a&&!o)throw new TypeError("Private accessor was defined without a setter");if("function"==typeof e?t!==e||!o:!e.has(t))throw new TypeError("Cannot write private member to an object whose class did not declare it");return"a"===a?o.call(t,i):o?o.value=i:e.set(t,i),i},R=function(t,e,i,a){if("a"===i&&!a)throw new TypeError("Private accessor was defined without a getter");if("function"==typeof e?t!==e||!a:!e.has(t))throw new TypeError("Cannot read private member from an object whose class did not declare it");return"m"===i?a:"a"===i?a.call(t):a?a.value:e.get(t)};const N={__proto__:null,enumerable:!0};Object.freeze(N);const L=(T=class{constructor(t,e={}){if(_.set(this,!1),w.set(this,!1),x.set(this,!1),E.set(this,!1),k.set(this,Date.now()),A.set(this,!1),S.set(this,void 0),M.set(this,void 0),C.set(this,void 0),this.NONE=0,this.CAPTURING_PHASE=1,this.AT_TARGET=2,this.BUBBLING_PHASE=3,0===arguments.length)throw new Error("The type argument must be specified");if("object"!=typeof e||!e)throw new Error('The "options" argument must be an object');const{bubbles:i,cancelable:a,composed:o}=e;z(this,_,!!a,"f"),z(this,w,!!i,"f"),z(this,x,!!o,"f"),z(this,S,`${t}`,"f"),z(this,M,null,"f"),z(this,C,!1,"f")}initEvent(t,e,i){throw new Error("Method not implemented.")}stopImmediatePropagation(){this.stopPropagation()}preventDefault(){z(this,E,!0,"f")}get target(){return R(this,M,"f")}get currentTarget(){return R(this,M,"f")}get srcElement(){return R(this,M,"f")}get type(){return R(this,S,"f")}get cancelable(){return R(this,_,"f")}get defaultPrevented(){return R(this,_,"f")&&R(this,E,"f")}get timeStamp(){return R(this,k,"f")}composedPath(){return R(this,C,"f")?[R(this,M,"f")]:[]}get returnValue(){return!R(this,_,"f")||!R(this,E,"f")}get bubbles(){return R(this,w,"f")}get composed(){return R(this,x,"f")}get eventPhase(){return R(this,C,"f")?T.AT_TARGET:T.NONE}get cancelBubble(){return R(this,A,"f")}set cancelBubble(t){t&&z(this,A,!0,"f")}stopPropagation(){z(this,A,!0,"f")}get isTrusted(){return!1}},_=new WeakMap,w=new WeakMap,x=new WeakMap,E=new WeakMap,k=new WeakMap,A=new WeakMap,S=new WeakMap,M=new WeakMap,C=new WeakMap,T.NONE=0,T.CAPTURING_PHASE=1,T.AT_TARGET=2,T.BUBBLING_PHASE=3,T);Object.defineProperties(L.prototype,{initEvent:N,stopImmediatePropagation:N,preventDefault:N,target:N,currentTarget:N,srcElement:N,type:N,cancelable:N,defaultPrevented:N,timeStamp:N,composedPath:N,returnValue:N,bubbles:N,composed:N,eventPhase:N,cancelBubble:N,stopPropagation:N,isTrusted:N});const U=(O=class extends L{constructor(t,e={}){super(t,e),P.set(this,void 0),z(this,P,e?.detail??null,"f")}initCustomEvent(t,e,i,a){throw new Error("Method not implemented.")}get detail(){return R(this,P,"f")}},P=new WeakMap,O);Object.defineProperties(U.prototype,{detail:N});const D=L,I=U;
/**
   * @license
   * Copyright 2024 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var j;(j=class{constructor(){this.STYLE_RULE=1,this.CHARSET_RULE=2,this.IMPORT_RULE=3,this.MEDIA_RULE=4,this.FONT_FACE_RULE=5,this.PAGE_RULE=6,this.NAMESPACE_RULE=10,this.KEYFRAMES_RULE=7,this.KEYFRAME_RULE=8,this.SUPPORTS_RULE=12,this.COUNTER_STYLE_RULE=11,this.FONT_FEATURE_VALUES_RULE=14,this.MARGIN_RULE=9,this.__parentStyleSheet=null,this.cssText=""}get parentRule(){return null}get parentStyleSheet(){return this.__parentStyleSheet}get type(){return 0}}).STYLE_RULE=1,j.CHARSET_RULE=2,j.IMPORT_RULE=3,j.MEDIA_RULE=4,j.FONT_FACE_RULE=5,j.PAGE_RULE=6,j.NAMESPACE_RULE=10,j.KEYFRAMES_RULE=7,j.KEYFRAME_RULE=8,j.SUPPORTS_RULE=12,j.COUNTER_STYLE_RULE=11,j.FONT_FEATURE_VALUES_RULE=14,j.MARGIN_RULE=9,
/**
   * @license
   * Copyright 2019 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
globalThis.Event??=D,globalThis.CustomEvent??=I;const B=Symbol(),V=t=>"boolean"==typeof t?t:t?.capture??!1,F={__proto__:null,enumerable:!0};Object.freeze(F);class H{constructor(){this.__eventListeners=new Map,this.__captureEventListeners=new Map}addEventListener(t,e,i){if(null==e)return;const a=V(i)?this.__captureEventListeners:this.__eventListeners;let o=a.get(t);if(void 0===o)o=new Map,a.set(t,o);else if(o.has(e))return;const s="object"==typeof i&&i?i:{};s.signal?.addEventListener("abort",()=>this.removeEventListener(t,e,i)),o.set(e,s??{})}removeEventListener(t,e,i){if(null==e)return;const a=V(i)?this.__captureEventListeners:this.__eventListeners,o=a.get(t);void 0!==o&&(o.delete(e),o.size||a.delete(t))}dispatchEvent(t){let e=this.__resolveFullEventPath();!t.composed&&this.__host&&(e=e.slice(0,e.indexOf(this.__host)));let i=!1,a=!1,o=D.NONE,s=null,n=null,r=null;const l=t.stopPropagation,d=t.stopImmediatePropagation;Object.defineProperties(t,{target:{get:()=>s??n,...F},srcElement:{get:()=>t.target,...F},currentTarget:{get:()=>r,...F},eventPhase:{get:()=>o,...F},composedPath:{value:()=>e,...F},stopPropagation:{value:()=>{i=!0,l.call(t)},...F},stopImmediatePropagation:{value:()=>{a=!0,d.call(t)},...F}});const h=(e,i,a)=>{"function"==typeof e?e(t):"function"==typeof e?.handleEvent&&e.handleEvent(t),i.once&&a.delete(e)},p=()=>(r=null,o=D.NONE,!t.defaultPrevented),c=e.slice().reverse();s=this.__host&&t.composed?null:this;const g=t=>{for(n=this;n.__host&&t.includes(n.__host);)n=n.__host};for(const e of c){s||n&&n!==e.__host||g(c.slice(c.indexOf(e))),r=e,o=e===t.target?D.AT_TARGET:D.CAPTURING_PHASE;const l=e.__captureEventListeners.get(t.type);if(l)for(const[t,e]of l)if(h(t,e,l),a)return p();if(i)return p()}const u=t.bubbles?e:[this];n=null;for(const e of u){s||n&&e!==n.__host||g(u.slice(0,u.indexOf(e)+1)),r=e,o=e===t.target?D.AT_TARGET:D.BUBBLING_PHASE;const l=e.__eventListeners.get(t.type);if(l)for(const[t,e]of l)if(h(t,e,l),a)return p();if(i)return p()}return p()}__resolveFullEventPath(){return this.__eventPathCache?this.__eventPathCache:this.__eventTargetParent?this.__eventPathCache=[this,...this.__eventTargetParent.__resolveFullEventPath()]:this.__eventPathCache=[this,Q,ot]}}const W=new WeakMap,Y=t=>{let e=W.get(t);return void 0===e&&W.set(t,e=new Map),e},q=class extends H{getRootNode(t){if(t?.composed)return Z;const e=this.__host;return e?.__shadowRoot??Z}},G=class extends q{get adoptedStyleSheets(){return[]}createTreeWalker(){return{}}createTextNode(){return{}}createElement(){return{}}},Q=new G,Z=Q,K=class extends q{constructor(t){if(super(),t!==B)throw new TypeError("Illegal constructor");Object.assign(this,globalThis,{CustomElementRegistry:it,customElements:at,document:Z,Document:G,Element:J,EventTarget:H,HTMLElement:X,Node:q,ShadowRoot:et,window:this,Window:K})}},J=class extends q{constructor(){super(...arguments),this.__shadowRootMode=null,this.__shadowRoot=null,this.__internals=null}get attributes(){return Array.from(Y(this)).map(([t,e])=>({name:t,value:e}))}get shadowRoot(){return"closed"===this.__shadowRootMode?null:this.__shadowRoot}get localName(){return this.constructor.__localName}get tagName(){return this.localName?.toUpperCase()}setAttribute(t,e){Y(this).set(t,String(e))}removeAttribute(t){Y(this).delete(t)}toggleAttribute(t,e){return this.hasAttribute(t)?!(void 0===e||!e)||(this.removeAttribute(t),!1):!(void 0!==e&&!e)&&(this.setAttribute(t,""),!0)}hasAttribute(t){return Y(this).has(t)}attachShadow(t){this.__shadowRootMode=t.mode;const e=new et(B,t);return e.__eventTargetParent=this,e.__host=this,this.__shadowRoot=e}attachInternals(){if(null!==this.__internals)throw new Error("Failed to execute 'attachInternals' on 'HTMLElement': ElementInternals for the specified element was already attached.");const t=new b(this);return this.__internals=t,t}getAttribute(t){return Y(this).get(t)??null}},X=class extends J{},tt=X,et=class extends q{get host(){return this.__host}constructor(t,e){if(super(),t!=t)throw new TypeError("Illegal constructor");this.mode=e.mode}};globalThis.litServerRoot??=Object.defineProperty(new tt,"localName",{get:()=>"lit-server-root"});class it{constructor(){this.__definitions=new Map,this.__reverseDefinitions=new Map,this.__pendingWhenDefineds=new Map}define(t,e){if(this.__definitions.has(t)){if("development"!==process.env.NODE_ENV)throw new Error(`Failed to execute 'define' on 'CustomElementRegistry': the name "${t}" has already been used with this registry`);console.warn(`'CustomElementRegistry' already has "${t}" defined. This may have been caused by live reload or hot module replacement in which case it can be safely ignored.\nMake sure to test your application with a production build as repeat registrations will throw in production.`)}if(this.__reverseDefinitions.has(e))throw new Error(`Failed to execute 'define' on 'CustomElementRegistry': the constructor has already been used with this registry for the tag name ${this.__reverseDefinitions.get(e)}`);e.__localName=t,this.__definitions.set(t,{ctor:e,observedAttributes:e.observedAttributes??[]}),this.__reverseDefinitions.set(e,t),this.__pendingWhenDefineds.get(t)?.resolve(e),this.__pendingWhenDefineds.delete(t)}get(t){const e=this.__definitions.get(t);return e?.ctor}getName(t){return this.__reverseDefinitions.get(t)??null}initialize(t){throw new Error("customElements.initialize is not currently supported in SSR. Please file a bug if you need it.")}upgrade(t){throw new Error("customElements.upgrade is not currently supported in SSR. Please file a bug if you need it.")}async whenDefined(t){const e=this.__definitions.get(t);if(e)return e.ctor;let i=this.__pendingWhenDefineds.get(t);return i||(i=function(){let t,e;return{promise:new Promise((i,a)=>{t=i,e=a}),resolve:t,reject:e}}(),this.__pendingWhenDefineds.set(t,i)),i.promise}}const at=new it,ot=new K(B),st=globalThis,nt=st.ShadowRoot&&(void 0===st.ShadyCSS||st.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,rt=Symbol(),lt=new WeakMap;let dt=class{constructor(t,e,i){if(this._$cssResult$=!0,i!==rt)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const e=this.t;if(nt&&void 0===t){const i=void 0!==e&&1===e.length;i&&(t=lt.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),i&&lt.set(e,t))}return t}toString(){return this.cssText}};const ht=t=>new dt("string"==typeof t?t:t+"",void 0,rt),pt=(t,...e)=>{const i=1===t.length?t[0]:e.reduce((e,i,a)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+t[a+1],t[0]);return new dt(i,t,rt)},ct=(t,e)=>{nt?t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet):e.forEach(e=>{const i=document.createElement("style"),a=st.litNonce;void 0!==a&&i.setAttribute("nonce",a),i.textContent=e.cssText,t.appendChild(i)})},gt=nt||void 0===st.CSSStyleSheet?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const i of t.cssRules)e+=i.cssText;return ht(e)})(t):t;
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */var ut,yt;const ft=globalThis;null!==(ut=ft.customElements)&&void 0!==ut||(ft.customElements=at);const mt=ft.trustedTypes,vt=mt?mt.emptyScript:"",bt=ft.reactiveElementPolyfillSupport,_t={toAttribute(t,e){switch(e){case Boolean:t=t?vt:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let i=t;switch(e){case Boolean:i=null!==t;break;case Number:i=null===t?null:Number(t);break;case Object:case Array:try{i=JSON.parse(t)}catch(t){i=null}}return i}},wt=(t,e)=>e!==t&&(e==e||t==t),$t={attribute:!0,type:String,converter:_t,reflect:!1,hasChanged:wt},xt="finalized";let Et=class extends(globalThis.HTMLElement??tt){constructor(){super(),this._$Ei=new Map,this.isUpdatePending=!1,this.hasUpdated=!1,this._$El=null,this._$Eu()}static addInitializer(t){var e;this.finalize(),(null!==(e=this.h)&&void 0!==e?e:this.h=[]).push(t)}static get observedAttributes(){this.finalize();const t=[];return this.elementProperties.forEach((e,i)=>{const a=this._$Ep(i,e);void 0!==a&&(this._$Ev.set(a,i),t.push(a))}),t}static createProperty(t,e=$t){if(e.state&&(e.attribute=!1),this.finalize(),this.elementProperties.set(t,e),!e.noAccessor&&!this.prototype.hasOwnProperty(t)){const i="symbol"==typeof t?Symbol():"__"+t,a=this.getPropertyDescriptor(t,i,e);void 0!==a&&Object.defineProperty(this.prototype,t,a)}}static getPropertyDescriptor(t,e,i){return{get(){return this[e]},set(a){const o=this[t];this[e]=a,this.requestUpdate(t,o,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)||$t}static finalize(){if(this.hasOwnProperty(xt))return!1;this[xt]=!0;const t=Object.getPrototypeOf(this);if(t.finalize(),void 0!==t.h&&(this.h=[...t.h]),this.elementProperties=new Map(t.elementProperties),this._$Ev=new Map,this.hasOwnProperty("properties")){const t=this.properties,e=[...Object.getOwnPropertyNames(t),...Object.getOwnPropertySymbols(t)];for(const i of e)this.createProperty(i,t[i])}return this.elementStyles=this.finalizeStyles(this.styles),!0}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const i=new Set(t.flat(1/0).reverse());for(const t of i)e.unshift(gt(t))}else void 0!==t&&e.push(gt(t));return e}static _$Ep(t,e){const i=e.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof t?t.toLowerCase():void 0}_$Eu(){var t;this._$E_=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$Eg(),this.requestUpdate(),null===(t=this.constructor.h)||void 0===t||t.forEach(t=>t(this))}addController(t){var e,i;(null!==(e=this._$ES)&&void 0!==e?e:this._$ES=[]).push(t),void 0!==this.renderRoot&&this.isConnected&&(null===(i=t.hostConnected)||void 0===i||i.call(t))}removeController(t){var e;null===(e=this._$ES)||void 0===e||e.splice(this._$ES.indexOf(t)>>>0,1)}_$Eg(){this.constructor.elementProperties.forEach((t,e)=>{this.hasOwnProperty(e)&&(this._$Ei.set(e,this[e]),delete this[e])})}createRenderRoot(){var t;const e=null!==(t=this.shadowRoot)&&void 0!==t?t:this.attachShadow(this.constructor.shadowRootOptions);return ct(e,this.constructor.elementStyles),e}connectedCallback(){var t;void 0===this.renderRoot&&(this.renderRoot=this.createRenderRoot()),this.enableUpdating(!0),null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostConnected)||void 0===e?void 0:e.call(t)})}enableUpdating(t){}disconnectedCallback(){var t;null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostDisconnected)||void 0===e?void 0:e.call(t)})}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$EO(t,e,i=$t){var a;const o=this.constructor._$Ep(t,i);if(void 0!==o&&!0===i.reflect){const s=(void 0!==(null===(a=i.converter)||void 0===a?void 0:a.toAttribute)?i.converter:_t).toAttribute(e,i.type);this._$El=t,null==s?this.removeAttribute(o):this.setAttribute(o,s),this._$El=null}}_$AK(t,e){var i;const a=this.constructor,o=a._$Ev.get(t);if(void 0!==o&&this._$El!==o){const t=a.getPropertyOptions(o),s="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==(null===(i=t.converter)||void 0===i?void 0:i.fromAttribute)?t.converter:_t;this._$El=o,this[o]=s.fromAttribute(e,t.type),this._$El=null}}requestUpdate(t,e,i){let a=!0;void 0!==t&&(((i=i||this.constructor.getPropertyOptions(t)).hasChanged||wt)(this[t],e)?(this._$AL.has(t)||this._$AL.set(t,e),!0===i.reflect&&this._$El!==t&&(void 0===this._$EC&&(this._$EC=new Map),this._$EC.set(t,i))):a=!1),!this.isUpdatePending&&a&&(this._$E_=this._$Ej())}async _$Ej(){this.isUpdatePending=!0;try{await this._$E_}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){var t;if(!this.isUpdatePending)return;this.hasUpdated,this._$Ei&&(this._$Ei.forEach((t,e)=>this[e]=t),this._$Ei=void 0);let e=!1;const i=this._$AL;try{e=this.shouldUpdate(i),e?(this.willUpdate(i),null===(t=this._$ES)||void 0===t||t.forEach(t=>{var e;return null===(e=t.hostUpdate)||void 0===e?void 0:e.call(t)}),this.update(i)):this._$Ek()}catch(t){throw e=!1,this._$Ek(),t}e&&this._$AE(i)}willUpdate(t){}_$AE(t){var e;null===(e=this._$ES)||void 0===e||e.forEach(t=>{var e;return null===(e=t.hostUpdated)||void 0===e?void 0:e.call(t)}),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$Ek(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$E_}shouldUpdate(t){return!0}update(t){void 0!==this._$EC&&(this._$EC.forEach((t,e)=>this._$EO(e,this[e],t)),this._$EC=void 0),this._$Ek()}updated(t){}firstUpdated(t){}};
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var kt;Et[xt]=!0,Et.elementProperties=new Map,Et.elementStyles=[],Et.shadowRootOptions={mode:"open"},null==bt||bt({ReactiveElement:Et}),(null!==(yt=ft.reactiveElementVersions)&&void 0!==yt?yt:ft.reactiveElementVersions=[]).push("1.6.3");const At=globalThis,St=At.trustedTypes,Mt=St?St.createPolicy("lit-html",{createHTML:t=>t}):void 0,Ct="$lit$",Tt=`lit$${(Math.random()+"").slice(9)}$`,Pt="?"+Tt,Ot=`<${Pt}>`,zt=void 0===At.document?{createTreeWalker:()=>({})}:document,Rt=()=>zt.createComment(""),Nt=t=>null===t||"object"!=typeof t&&"function"!=typeof t,Lt=Array.isArray,Ut="[ \t\n\f\r]",Dt=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,It=/-->/g,jt=/>/g,Bt=RegExp(`>|${Ut}(?:([^\\s"'>=/]+)(${Ut}*=${Ut}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),Vt=/'/g,Ft=/"/g,Ht=/^(?:script|style|textarea|title)$/i,Wt=(t=>(e,...i)=>({_$litType$:t,strings:e,values:i}))(1),Yt=Symbol.for("lit-noChange"),qt=Symbol.for("lit-nothing"),Gt=new WeakMap,Qt=zt.createTreeWalker(zt,129,null,!1);function Zt(t,e){if(!Array.isArray(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==Mt?Mt.createHTML(e):e}const Kt=(t,e)=>{const i=t.length-1,a=[];let o,s=2===e?"<svg>":"",n=Dt;for(let e=0;e<i;e++){const i=t[e];let r,l,d=-1,h=0;for(;h<i.length&&(n.lastIndex=h,l=n.exec(i),null!==l);)h=n.lastIndex,n===Dt?"!--"===l[1]?n=It:void 0!==l[1]?n=jt:void 0!==l[2]?(Ht.test(l[2])&&(o=RegExp("</"+l[2],"g")),n=Bt):void 0!==l[3]&&(n=Bt):n===Bt?">"===l[0]?(n=null!=o?o:Dt,d=-1):void 0===l[1]?d=-2:(d=n.lastIndex-l[2].length,r=l[1],n=void 0===l[3]?Bt:'"'===l[3]?Ft:Vt):n===Ft||n===Vt?n=Bt:n===It||n===jt?n=Dt:(n=Bt,o=void 0);const p=n===Bt&&t[e+1].startsWith("/>")?" ":"";s+=n===Dt?i+Ot:d>=0?(a.push(r),i.slice(0,d)+Ct+i.slice(d)+Tt+p):i+Tt+(-2===d?(a.push(void 0),e):p)}return[Zt(t,s+(t[i]||"<?>")+(2===e?"</svg>":"")),a]};class Jt{constructor({strings:t,_$litType$:e},i){let a;this.parts=[];let o=0,s=0;const n=t.length-1,r=this.parts,[l,d]=Kt(t,e);if(this.el=Jt.createElement(l,i),Qt.currentNode=this.el.content,2===e){const t=this.el.content,e=t.firstChild;e.remove(),t.append(...e.childNodes)}for(;null!==(a=Qt.nextNode())&&r.length<n;){if(1===a.nodeType){if(a.hasAttributes()){const t=[];for(const e of a.getAttributeNames())if(e.endsWith(Ct)||e.startsWith(Tt)){const i=d[s++];if(t.push(e),void 0!==i){const t=a.getAttribute(i.toLowerCase()+Ct).split(Tt),e=/([.?@])?(.*)/.exec(i);r.push({type:1,index:o,name:e[2],strings:t,ctor:"."===e[1]?ae:"?"===e[1]?se:"@"===e[1]?ne:ie})}else r.push({type:6,index:o})}for(const e of t)a.removeAttribute(e)}if(Ht.test(a.tagName)){const t=a.textContent.split(Tt),e=t.length-1;if(e>0){a.textContent=St?St.emptyScript:"";for(let i=0;i<e;i++)a.append(t[i],Rt()),Qt.nextNode(),r.push({type:2,index:++o});a.append(t[e],Rt())}}}else if(8===a.nodeType)if(a.data===Pt)r.push({type:2,index:o});else{let t=-1;for(;-1!==(t=a.data.indexOf(Tt,t+1));)r.push({type:7,index:o}),t+=Tt.length-1}o++}}static createElement(t,e){const i=zt.createElement("template");return i.innerHTML=t,i}}function Xt(t,e,i=t,a){var o,s,n,r;if(e===Yt)return e;let l=void 0!==a?null===(o=i._$Co)||void 0===o?void 0:o[a]:i._$Cl;const d=Nt(e)?void 0:e._$litDirective$;return(null==l?void 0:l.constructor)!==d&&(null===(s=null==l?void 0:l._$AO)||void 0===s||s.call(l,!1),void 0===d?l=void 0:(l=new d(t),l._$AT(t,i,a)),void 0!==a?(null!==(n=(r=i)._$Co)&&void 0!==n?n:r._$Co=[])[a]=l:i._$Cl=l),void 0!==l&&(e=Xt(t,l._$AS(t,e.values),l,a)),e}class te{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){var e;const{el:{content:i},parts:a}=this._$AD,o=(null!==(e=null==t?void 0:t.creationScope)&&void 0!==e?e:zt).importNode(i,!0);Qt.currentNode=o;let s=Qt.nextNode(),n=0,r=0,l=a[0];for(;void 0!==l;){if(n===l.index){let e;2===l.type?e=new ee(s,s.nextSibling,this,t):1===l.type?e=new l.ctor(s,l.name,l.strings,this,t):6===l.type&&(e=new re(s,this,t)),this._$AV.push(e),l=a[++r]}n!==(null==l?void 0:l.index)&&(s=Qt.nextNode(),n++)}return Qt.currentNode=zt,o}v(t){let e=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}}class ee{constructor(t,e,i,a){var o;this.type=2,this._$AH=qt,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=a,this._$Cp=null===(o=null==a?void 0:a.isConnected)||void 0===o||o}get _$AU(){var t,e;return null!==(e=null===(t=this._$AM)||void 0===t?void 0:t._$AU)&&void 0!==e?e:this._$Cp}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===(null==t?void 0:t.nodeType)&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=Xt(this,t,e),Nt(t)?t===qt||null==t||""===t?(this._$AH!==qt&&this._$AR(),this._$AH=qt):t!==this._$AH&&t!==Yt&&this._(t):void 0!==t._$litType$?this.g(t):void 0!==t.nodeType?this.$(t):(t=>Lt(t)||"function"==typeof(null==t?void 0:t[Symbol.iterator]))(t)?this.T(t):this._(t)}k(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}$(t){this._$AH!==t&&(this._$AR(),this._$AH=this.k(t))}_(t){this._$AH!==qt&&Nt(this._$AH)?this._$AA.nextSibling.data=t:this.$(zt.createTextNode(t)),this._$AH=t}g(t){var e;const{values:i,_$litType$:a}=t,o="number"==typeof a?this._$AC(t):(void 0===a.el&&(a.el=Jt.createElement(Zt(a.h,a.h[0]),this.options)),a);if((null===(e=this._$AH)||void 0===e?void 0:e._$AD)===o)this._$AH.v(i);else{const t=new te(o,this),e=t.u(this.options);t.v(i),this.$(e),this._$AH=t}}_$AC(t){let e=Gt.get(t.strings);return void 0===e&&Gt.set(t.strings,e=new Jt(t)),e}T(t){Lt(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let i,a=0;for(const o of t)a===e.length?e.push(i=new ee(this.k(Rt()),this.k(Rt()),this,this.options)):i=e[a],i._$AI(o),a++;a<e.length&&(this._$AR(i&&i._$AB.nextSibling,a),e.length=a)}_$AR(t=this._$AA.nextSibling,e){var i;for(null===(i=this._$AP)||void 0===i||i.call(this,!1,!0,e);t&&t!==this._$AB;){const e=t.nextSibling;t.remove(),t=e}}setConnected(t){var e;void 0===this._$AM&&(this._$Cp=t,null===(e=this._$AP)||void 0===e||e.call(this,t))}}class ie{constructor(t,e,i,a,o){this.type=1,this._$AH=qt,this._$AN=void 0,this.element=t,this.name=e,this._$AM=a,this.options=o,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=qt}get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}_$AI(t,e=this,i,a){const o=this.strings;let s=!1;if(void 0===o)t=Xt(this,t,e,0),s=!Nt(t)||t!==this._$AH&&t!==Yt,s&&(this._$AH=t);else{const a=t;let n,r;for(t=o[0],n=0;n<o.length-1;n++)r=Xt(this,a[i+n],e,n),r===Yt&&(r=this._$AH[n]),s||(s=!Nt(r)||r!==this._$AH[n]),r===qt?t=qt:t!==qt&&(t+=(null!=r?r:"")+o[n+1]),this._$AH[n]=r}s&&!a&&this.j(t)}j(t){t===qt?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,null!=t?t:"")}}class ae extends ie{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===qt?void 0:t}}const oe=St?St.emptyScript:"";class se extends ie{constructor(){super(...arguments),this.type=4}j(t){t&&t!==qt?this.element.setAttribute(this.name,oe):this.element.removeAttribute(this.name)}}class ne extends ie{constructor(t,e,i,a,o){super(t,e,i,a,o),this.type=5}_$AI(t,e=this){var i;if((t=null!==(i=Xt(this,t,e,0))&&void 0!==i?i:qt)===Yt)return;const a=this._$AH,o=t===qt&&a!==qt||t.capture!==a.capture||t.once!==a.once||t.passive!==a.passive,s=t!==qt&&(a===qt||o);o&&this.element.removeEventListener(this.name,this,a),s&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){var e,i;"function"==typeof this._$AH?this._$AH.call(null!==(i=null===(e=this.options)||void 0===e?void 0:e.host)&&void 0!==i?i:this.element,t):this._$AH.handleEvent(t)}}class re{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){Xt(this,t)}}const le=At.litHtmlPolyfillSupport;null==le||le(Jt,ee),(null!==(kt=At.litHtmlVersions)&&void 0!==kt?kt:At.litHtmlVersions=[]).push("2.8.0");
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
var de,he;class pe extends Et{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){var t,e;const i=super.createRenderRoot();return null!==(t=(e=this.renderOptions).renderBefore)&&void 0!==t||(e.renderBefore=i.firstChild),i}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,i)=>{var a,o;const s=null!==(a=null==i?void 0:i.renderBefore)&&void 0!==a?a:e;let n=s._$litPart$;if(void 0===n){const t=null!==(o=null==i?void 0:i.renderBefore)&&void 0!==o?o:null;s._$litPart$=n=new ee(e.insertBefore(Rt(),t),t,void 0,null!=i?i:{})}return n._$AI(t),n})(e,this.renderRoot,this.renderOptions)}connectedCallback(){var t;super.connectedCallback(),null===(t=this._$Do)||void 0===t||t.setConnected(!0)}disconnectedCallback(){var t;super.disconnectedCallback(),null===(t=this._$Do)||void 0===t||t.setConnected(!1)}render(){return Yt}}pe.finalized=!0,pe._$litElement$=!0,null===(de=globalThis.litElementHydrateSupport)||void 0===de||de.call(globalThis,{LitElement:pe});const ce=globalThis.litElementPolyfillSupport;null==ce||ce({LitElement:pe}),(null!==(he=globalThis.litElementVersions)&&void 0!==he?he:globalThis.litElementVersions=[]).push("3.3.3");const ge=ht("var(--fds-radius-compact, 2px)"),ue=ht("var(--fds-style-elevation-200, 0px 6px 6px 0px rgba(0, 0, 0, 0.23), 0px 3px 6px 0px rgba(0, 0, 0, 0.16))"),ye=ht("var(--fds-typography-body-default-font-family, 'Public Sans')"),fe=ht("var(--fds-typography-body-default-font-size, 16px)"),me=ht("var(--fds-typography-body-default-letter-spacing, 0px)"),ve=ht("var(--fds-typography-body-default-line-height, 150%)"),be=ht("var(--fds-typography-body-default-font-weight, 400)"),_e=ht("var(--fds-typography-body-default-display, inline-block)"),we=ht("var(--fds-typography-body-large-font-family, 'Public Sans')"),$e=ht("var(--fds-typography-body-large-font-size, 18px)"),xe=ht("var(--fds-typography-body-large-letter-spacing, 0px)"),Ee=ht("var(--fds-typography-body-large-line-height, 150%)"),ke=ht("var(--fds-typography-body-large-font-weight, 400)"),Ae=ht("var(--fds-typography-body-large-display, inline-block)"),Se=ht("var(--fds-typography-body-micro-font-family, 'Public Sans')"),Me=ht("var(--fds-typography-body-micro-font-size, 12px)"),Ce=ht("var(--fds-typography-body-micro-letter-spacing, 0px)"),Te=ht("var(--fds-typography-body-micro-line-height, 150%)"),Pe=ht("var(--fds-typography-body-micro-font-weight, 400)"),Oe=ht("var(--fds-typography-body-micro-display, inline-block)"),ze=ht("var(--fds-typography-body-small-font-family, 'Public Sans')"),Re=ht("var(--fds-typography-body-small-font-size, 14px)"),Ne=ht("var(--fds-typography-body-small-letter-spacing, 0px)"),Le=ht("var(--fds-typography-body-small-line-height, 150%)"),Ue=ht("var(--fds-typography-body-small-font-weight, 400)"),De=ht("var(--fds-typography-body-small-display, inline-block)"),Ie=ht("var(--fds-typography-emphasis-default-font-family, 'Public Sans')"),je=ht("var(--fds-typography-emphasis-default-font-size, 16px)"),Be=ht("var(--fds-typography-emphasis-default-letter-spacing, 0px)"),Ve=ht("var(--fds-typography-emphasis-default-line-height, 150%)"),Fe=ht("var(--fds-typography-emphasis-default-font-weight, 700)"),He=ht("var(--fds-typography-emphasis-default-display, inline-block)"),We=ht("var(--fds-typography-emphasis-large-font-family, 'Public Sans')"),Ye=ht("var(--fds-typography-emphasis-large-font-size, 18px)"),qe=ht("var(--fds-typography-emphasis-large-letter-spacing, 0px)"),Ge=ht("var(--fds-typography-emphasis-large-line-height, 150%)"),Qe=ht("var(--fds-typography-emphasis-large-font-weight, 700)"),Ze=ht("var(--fds-typography-emphasis-large-display, inline-block)"),Ke=ht("var(--fds-typography-emphasis-micro-font-family, 'Public Sans')"),Je=ht("var(--fds-typography-emphasis-micro-font-size, 12px)"),Xe=ht("var(--fds-typography-emphasis-micro-letter-spacing, 0px)"),ti=ht("var(--fds-typography-emphasis-micro-line-height, 150%)"),ei=ht("var(--fds-typography-emphasis-micro-font-weight, 700)"),ii=ht("var(--fds-typography-emphasis-micro-display, inline-block)"),ai=ht("var(--fds-typography-emphasis-small-font-family, 'Public Sans')"),oi=ht("var(--fds-typography-emphasis-small-font-size, 14px)"),si=ht("var(--fds-typography-emphasis-small-letter-spacing, 0px)"),ni=ht("var(--fds-typography-emphasis-small-line-height, 150%)"),ri=ht("var(--fds-typography-emphasis-small-font-weight, 700)"),li=ht("var(--fds-typography-emphasis-small-display, inline-block)"),di=ht("var(--fds-typography-heading-large-heading-3-font-family, 'Public Sans', 'PublicSans-Bold')"),hi=ht("var(--fds-typography-heading-large-heading-3-font-size, 40px)"),pi=ht("var(--fds-typography-heading-large-heading-3-letter-spacing, 0px)"),ci=ht("var(--fds-typography-heading-large-heading-3-line-height, 110%)"),gi=ht("var(--fds-typography-heading-large-heading-3-font-weight, 700)"),ui=ht("var(--fds-typography-heading-large-heading-3-display, inline-block)"),yi=ht("var(--fds-typography-heading-large-heading-4-font-family, 'Public Sans', 'PublicSans-Bold')"),fi=ht("var(--fds-typography-heading-large-heading-4-font-size, 32px)"),mi=ht("var(--fds-typography-heading-large-heading-4-letter-spacing, 0px)"),vi=ht("var(--fds-typography-heading-large-heading-4-line-height, 110%)"),bi=ht("var(--fds-typography-heading-large-heading-4-font-weight, 700)"),_i=ht("var(--fds-typography-heading-large-heading-4-display, inline-block)"),wi=ht("var(--fds-typography-heading-large-heading-5-font-family, 'Public Sans', 'PublicSans-Bold')"),$i=ht("var(--fds-typography-heading-large-heading-5-font-size, 28px)"),xi=ht("var(--fds-typography-heading-large-heading-5-letter-spacing, 0px)"),Ei=ht("var(--fds-typography-heading-large-heading-5-line-height, 110%)"),ki=ht("var(--fds-typography-heading-large-heading-5-font-weight, 700)"),Ai=ht("var(--fds-typography-heading-large-heading-5-display, inline-block)"),Si=ht("var(--fds-typography-heading-large-heading-6-font-family, 'Public Sans', 'PublicSans-Bold')"),Mi=ht("var(--fds-typography-heading-large-heading-6-font-size, 20px)"),Ci=ht("var(--fds-typography-heading-large-heading-6-letter-spacing, 0px)"),Ti=ht("var(--fds-typography-heading-large-heading-6-line-height, 110%)"),Pi=ht("var(--fds-typography-heading-large-heading-6-font-weight, 700)"),Oi=ht("var(--fds-typography-heading-large-heading-6-display, inline-block)"),zi=ht("var(--fds-typography-heading-large-heading-1-font-family, 'Public Sans', 'PublicSans-Bold')"),Ri=ht("var(--fds-typography-heading-large-heading-1-font-size, 64px)"),Ni=ht("var(--fds-typography-heading-large-heading-1-letter-spacing, 0px)"),Li=ht("var(--fds-typography-heading-large-heading-1-line-height, 110%)"),Ui=ht("var(--fds-typography-heading-large-heading-1-font-weight, 700)"),Di=ht("var(--fds-typography-heading-large-heading-1-display, inline-block)"),Ii=ht("var(--fds-typography-heading-large-heading-2-font-family, 'Public Sans', 'PublicSans-Bold')"),ji=ht("var(--fds-typography-heading-large-heading-2-font-size, 48px)"),Bi=ht("var(--fds-typography-heading-large-heading-2-letter-spacing, 0px)"),Vi=ht("var(--fds-typography-heading-large-heading-2-line-height, 110%)"),Fi=ht("var(--fds-typography-heading-large-heading-2-font-weight, 700)"),Hi=ht("var(--fds-typography-heading-large-heading-2-display, inline-block)"),Wi=ht("var(--fds-typography-heading-small-heading-1-font-family, 'Public Sans', 'PublicSans-Bold')"),Yi=ht("var(--fds-typography-heading-small-heading-1-font-size, 42px)"),qi=ht("var(--fds-typography-heading-small-heading-1-letter-spacing, 0px)"),Gi=ht("var(--fds-typography-heading-small-heading-1-line-height, 110%)"),Qi=ht("var(--fds-typography-heading-small-heading-1-font-weight, 700)"),Zi=ht("var(--fds-typography-heading-small-heading-1-display, inline-block)"),Ki=ht("var(--fds-typography-heading-small-heading-2-font-family, 'Public Sans', 'PublicSans-Bold')"),Ji=ht("var(--fds-typography-heading-small-heading-2-font-size, 32px)"),Xi=ht("var(--fds-typography-heading-small-heading-2-letter-spacing, 0px)"),ta=ht("var(--fds-typography-heading-small-heading-2-line-height, 110%)"),ea=ht("var(--fds-typography-heading-small-heading-2-font-weight, 700)"),ia=ht("var(--fds-typography-heading-small-heading-2-display, inline-block)"),aa=ht("var(--fds-typography-heading-small-heading-3-font-family, 'Public Sans', 'PublicSans-Bold')"),oa=ht("var(--fds-typography-heading-small-heading-3-font-size, 28px)"),sa=ht("var(--fds-typography-heading-small-heading-3-letter-spacing, 0px)"),na=ht("var(--fds-typography-heading-small-heading-3-line-height, 110%)"),ra=ht("var(--fds-typography-heading-small-heading-3-font-weight, 700)"),la=ht("var(--fds-typography-heading-small-heading-3-display, inline-block)"),da=ht("var(--fds-typography-heading-small-heading-4-font-family, 'Public Sans', 'PublicSans-Bold')"),ha=ht("var(--fds-typography-heading-small-heading-4-font-size, 24px)"),pa=ht("var(--fds-typography-heading-small-heading-4-letter-spacing, 0px)"),ca=ht("var(--fds-typography-heading-small-heading-4-line-height, 110%)"),ga=ht("var(--fds-typography-heading-small-heading-4-font-weight, 700)"),ua=ht("var(--fds-typography-heading-small-heading-4-display, inline-block)"),ya=ht("var(--fds-typography-heading-small-heading-5-font-family, 'Public Sans', 'PublicSans-Bold')"),fa=ht("var(--fds-typography-heading-small-heading-5-font-size, 18px)"),ma=ht("var(--fds-typography-heading-small-heading-5-letter-spacing, 0px)"),va=ht("var(--fds-typography-heading-small-heading-5-line-height, 110%)"),ba=ht("var(--fds-typography-heading-small-heading-5-font-weight, 700)"),_a=ht("var(--fds-typography-heading-small-heading-5-display, inline-block)"),wa=ht("var(--fds-typography-heading-small-heading-6-font-family, 'Public Sans', 'PublicSans-Bold')"),$a=ht("var(--fds-typography-heading-small-heading-6-font-size, 16px)"),xa=ht("var(--fds-typography-heading-small-heading-6-letter-spacing, 0px)"),Ea=ht("var(--fds-typography-heading-small-heading-6-line-height, 110%)"),ka=ht("var(--fds-typography-heading-small-heading-6-font-weight, 700)"),Aa=ht("var(--fds-typography-heading-small-heading-6-display, inline-block)"),Sa=ht("var(--fds-typography-link-large-font-family, 'Public Sans')"),Ma=ht("var(--fds-typography-link-large-font-size, 18px)"),Ca=ht("var(--fds-typography-link-large-letter-spacing, 0px)"),Ta=ht("var(--fds-typography-link-large-line-height, 150%)"),Pa=ht("var(--fds-typography-link-large-font-weight, 400)"),Oa=ht("var(--fds-typography-link-large-text-decoration, underline)"),za=ht("var(--fds-typography-link-large-display, inline-block)"),Ra=ht("var(--fds-typography-link-micro-font-family, 'Public Sans')"),Na=ht("var(--fds-typography-link-micro-font-size, 12px)"),La=ht("var(--fds-typography-link-micro-letter-spacing, 0px)"),Ua=ht("var(--fds-typography-link-micro-line-height, 150%)"),Da=ht("var(--fds-typography-link-micro-font-weight, 400)"),Ia=ht("var(--fds-typography-link-micro-text-decoration, underline)"),ja=ht("var(--fds-typography-link-micro-display, inline-block)"),Ba=ht("var(--fds-typography-link-small-font-family, 'Public Sans')"),Va=ht("var(--fds-typography-link-small-font-size, 14px)"),Fa=ht("var(--fds-typography-link-small-letter-spacing, 0px)"),Ha=ht("var(--fds-typography-link-small-line-height, 150%)"),Wa=ht("var(--fds-typography-link-small-font-weight, 400)"),Ya=ht("var(--fds-typography-link-small-text-decoration, underline)"),qa=ht("var(--fds-typography-link-small-display, inline-block)"),Ga=ht("var(--fds-typography-link-default-font-family, 'Public Sans')"),Qa=ht("var(--fds-typography-link-default-font-size, 16px)"),Za=ht("var(--fds-typography-link-default-letter-spacing, 0px)"),Ka=ht("var(--fds-typography-link-default-line-height, 150%)"),Ja=ht("var(--fds-typography-link-default-font-weight, 400)"),Xa=ht("var(--fds-typography-link-default-text-decoration, underline)"),to=ht("var(--fds-typography-link-default-display, inline-block)"),eo=ht("var(--fds-typography-ui-helper-font-family, 'Public Sans', 'PublicSans-Regular')"),io=ht("var(--fds-typography-ui-helper-font-size, 15px)"),ao=ht("var(--fds-typography-ui-helper-letter-spacing, 0px)"),oo=ht("var(--fds-typography-ui-helper-line-height, 100%)"),so=ht("var(--fds-typography-ui-helper-font-weight, 400)"),no=ht("var(--fds-typography-ui-helper-display, inline-block)"),ro=ht("var(--fds-typography-ui-id-font-family, 'Roboto Mono')"),lo=ht("var(--fds-typography-ui-id-font-size, 13px)"),ho=ht("var(--fds-typography-ui-id-letter-spacing, 0px)"),po=ht("var(--fds-typography-ui-id-line-height, 100%)"),co=ht("var(--fds-typography-ui-id-font-weight, 700)"),go=ht("var(--fds-typography-ui-id-display, inline-block)"),uo=ht("var(--fds-typography-ui-label-font-family, 'Public Sans', 'PublicSans-Medium')"),yo=ht("var(--fds-typography-ui-label-font-size, 16px)"),fo=ht("var(--fds-typography-ui-label-letter-spacing, 0px)"),mo=ht("var(--fds-typography-ui-label-line-height, 22px)"),vo=ht("var(--fds-typography-ui-label-font-weight, 500)"),bo=ht("var(--fds-typography-ui-label-display, inline-block)"),_o=ht("var(--fds-typography-ui-placeholder-font-family, 'Public Sans', 'PublicSans-Medium')"),wo=ht("var(--fds-typography-ui-placeholder-font-size, 16px)"),$o=ht("var(--fds-typography-ui-placeholder-letter-spacing, 0px)"),xo=ht("var(--fds-typography-ui-placeholder-line-height, 100%)"),Eo=ht("var(--fds-typography-ui-placeholder-font-weight, 500)"),ko=ht("var(--fds-typography-ui-placeholder-display, inline-block)"),Ao=ht("var(--fds-typography-ui-tag-font-family, 'Public Sans', 'PublicSans-Bold')"),So=ht("var(--fds-typography-ui-tag-font-size, 16px)"),Mo=ht("var(--fds-typography-ui-tag-letter-spacing, 0px)"),Co=ht("var(--fds-typography-ui-tag-line-height, 100%)"),To=ht("var(--fds-typography-ui-tag-font-weight, 700)"),Po=ht("var(--fds-typography-ui-tag-display, inline-block)"),Oo=ht("var(--fds-color-brand-black, #000000)"),zo=ht("var(--fds-color-brand-white, #ffffff)"),Ro=ht("var(--fds-color-danger-200, #e55636)"),No=ht("var(--fds-color-interactive-100, #90cefe)"),Lo=ht("var(--fds-color-interactive-200, #1777f8)"),Uo=ht("var(--fds-color-neutral-50, #F6F6F6)"),Do=ht("var(--fds-color-neutral-100, #cdcdd7)"),Io=ht("var(--fds-color-neutral-200, #9696aa)"),jo=ht("var(--fds-color-text-300, #9696aa)"),Bo=ht("var(--fds-color-text-1000, #000000)");pt`
  .body-default-text {
    display: ${_e};
    font-family: ${ye};
    font-size: ${fe};
    font-weight: ${be};
    letter-spacing: ${me};
    line-height: ${ve};
  }
`,pt`
  .body-large-text {
    display: ${Ae};
    font-family: ${we};
    font-size: ${$e};
    font-weight: ${ke};
    letter-spacing: ${xe};
    line-height: ${Ee};
  }
`,pt`
  .body-micro-text {
    display: ${Oe};
    font-family: ${Se};
    font-size: ${Me};
    font-weight: ${Pe};
    letter-spacing: ${Ce};
    line-height: ${Te};
  }
`,pt`
  .body-small-text {
    display: ${De};
    font-family: ${ze};
    font-size: ${Re};
    font-weight: ${Ue};
    letter-spacing: ${Ne};
    line-height: ${Le};
  }
`,pt`
  .emphasis-default-text {
    display: ${He};
    font-family: ${Ie};
    font-size: ${je};
    font-weight: ${Fe};
    letter-spacing: ${Be};
    line-height: ${Ve};
  }
`,pt`
  .emphasis-large-text {
    display: ${Ze};
    font-family: ${We};
    font-size: ${Ye};
    font-weight: ${Qe};
    letter-spacing: ${qe};
    line-height: ${Ge};
  }
`,pt`
  .emphasis-micro-text {
    display: ${ii};
    font-family: ${Ke};
    font-size: ${Je};
    font-weight: ${ei};
    letter-spacing: ${Xe};
    line-height: ${ti};
  }
`,pt`
  .emphasis-small-text {
    display: ${li};
    font-family: ${ai};
    font-size: ${oi};
    font-weight: ${ri};
    letter-spacing: ${si};
    line-height: ${ni};
  }
`,pt`
  .heading-large-1-text {
    display: ${Di};
    font-family: ${zi};
    font-size: ${Ri};
    font-weight: ${Ui};
    letter-spacing: ${Ni};
    line-height: ${Li};
  }
`,pt`
  .heading-large-2-text {
    display: ${Hi};
    font-family: ${Ii};
    font-size: ${ji};
    font-weight: ${Fi};
    letter-spacing: ${Bi};
    line-height: ${Vi};
  }
`,pt`
  .heading-large-3-text {
    display: ${ui};
    font-family: ${di};
    font-size: ${hi};
    font-weight: ${gi};
    letter-spacing: ${pi};
    line-height: ${ci};
  }
`,pt`
  .heading-large-4-text {
    display: ${_i};
    font-family: ${yi};
    font-size: ${fi};
    font-weight: ${bi};
    letter-spacing: ${mi};
    line-height: ${vi};
  }
`,pt`
  .heading-large-5-text {
    display: ${Ai};
    font-family: ${wi};
    font-size: ${$i};
    font-weight: ${ki};
    letter-spacing: ${xi};
    line-height: ${Ei};
  }
`,pt`
  .heading-large-6-text {
    display: ${Oi};
    font-family: ${Si};
    font-size: ${Mi};
    font-weight: ${Pi};
    letter-spacing: ${Ci};
    line-height: ${Ti};
  }
`,pt`
  .heading-small-1-text {
    display: ${Zi};
    font-family: ${Wi};
    font-size: ${Yi};
    font-weight: ${Qi};
    letter-spacing: ${qi};
    line-height: ${Gi};
  }
`,pt`
  .heading-small-2-text {
    display: ${ia};
    font-family: ${Ki};
    font-size: ${Ji};
    font-weight: ${ea};
    letter-spacing: ${Xi};
    line-height: ${ta};
  }
`,pt`
  .heading-small-3-text {
    display: ${la};
    font-family: ${aa};
    font-size: ${oa};
    font-weight: ${ra};
    letter-spacing: ${sa};
    line-height: ${na};
  }
`,pt`
  .heading-small-4-text {
    display: ${ua};
    font-family: ${da};
    font-size: ${ha};
    font-weight: ${ga};
    letter-spacing: ${pa};
    line-height: ${ca};
  }
`,pt`
  .heading-small-5-text {
    display: ${_a};
    font-family: ${ya};
    font-size: ${fa};
    font-weight: ${ba};
    letter-spacing: ${ma};
    line-height: ${va};
  }
`,pt`
  .heading-small-6-text {
    display: ${Aa};
    font-family: ${wa};
    font-size: ${$a};
    font-weight: ${ka};
    letter-spacing: ${xa};
    line-height: ${Ea};
  }
`,pt`
  .link-default-text {
    display: ${to};
    font-family: ${Ga};
    font-size: ${Qa};
    font-weight: ${Ja};
    letter-spacing: ${Za};
    line-height: ${Ka};
    text-decoration: ${Xa};
  }
`,pt`
  .link-large-text {
    display: ${za};
    font-family: ${Sa};
    font-size: ${Ma};
    font-weight: ${Pa};
    letter-spacing: ${Ca};
    line-height: ${Ta};
    text-decoration: ${Oa};
  }
`,pt`
  .link-micro-text {
    display: ${ja};
    font-family: ${Ra};
    font-size: ${Na};
    font-weight: ${Da};
    letter-spacing: ${La};
    line-height: ${Ua};
    text-decoration: ${Ia};
  }
`,pt`
  .link-small-text {
    display: ${qa};
    font-family: ${Ba};
    font-size: ${Va};
    font-weight: ${Wa};
    letter-spacing: ${Fa};
    line-height: ${Ha};
    text-decoration: ${Ya};
  }
`,pt`
  .ui-helper-text {
    display: ${no};
    font-family: ${eo};
    font-size: ${io};
    font-weight: ${so};
    letter-spacing: ${ao};
    line-height: ${oo};
  }
`,pt`
  .ui-id-text {
    display: ${go};
    font-family: ${ro};
    font-size: ${lo};
    font-weight: ${co};
    letter-spacing: ${ho};
    line-height: ${po};
  }
`;const Vo=pt`
  .ui-label-text {
    display: ${bo};
    font-family: ${uo};
    font-size: ${yo};
    font-weight: ${vo};
    letter-spacing: ${fo};
    line-height: ${mo};
  }
`;pt`
  .ui-placeholder-text {
    display: ${ko};
    font-family: ${_o};
    font-size: ${wo};
    font-weight: ${Eo};
    letter-spacing: ${$o};
    line-height: ${xo};
  }
`,pt`
  .ui-tag-text {
    display: ${Po};
    font-family: ${Ao};
    font-size: ${So};
    font-weight: ${To};
    letter-spacing: ${Mo};
    line-height: ${Co};
  }
`
/**
   * @license
   * Copyright 2018 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */;const Fo=(t,e)=>"method"===e.kind&&e.descriptor&&!("value"in e.descriptor)?{...e,finisher(i){i.createProperty(e.key,t)}}:{kind:"field",key:Symbol(),placement:"own",descriptor:{},originalKey:e.key,initializer(){"function"==typeof e.initializer&&(this[e.key]=e.initializer.call(this))},finisher(i){i.createProperty(e.key,t)}};
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */function Ho(t){return(e,i)=>void 0!==i?((t,e,i)=>{e.constructor.createProperty(i,t)})(t,e,i):Fo(t,e)}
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
var Wo;null===(Wo=globalThis.HTMLSlotElement)||void 0===Wo||Wo.prototype.assignedElements;var Yo=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};class qo extends CustomEvent{constructor(t){super("select",{detail:t,bubbles:!0,cancelable:!0,composed:!1})}}class Go extends pe{constructor(){super(),this.options=[],this.disabled=!1,this.error=!1,this.multiple=!1,this.required=!1,this.addEventListener("blur",()=>this.getButton().ariaExpanded="false"),this._internals=this.attachInternals()}firstUpdated(){this.tabIndex=0,this.setValidity(),this.multiple&&this.setMultipleHeaderContent(),this.setFormValue()}render(){const t=t=>Wt`
      <li
        @click=${()=>this.handleSelect(t)}
        @keypress=${e=>this.handleKeypress(e,t)}
        class=${`ui-label-text option ${this.getOptionCssClass(t)}`}
        tabindex=${0}
        aria-selected=${this.value===t}
      >
        ${this.getLabel(t)}
      </li>
    `,e=t=>Wt`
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
    `,i=Wt`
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
    `,a=0===this.renderRoot.children.length;return Wt`
      <div class="dropdown-wrapper">
        <button
          @click=${()=>{const t=this.getButton();t.ariaExpanded=(!("true"===t.ariaExpanded)).toString()}}
          ?disabled=${this.disabled}
          class=${`ui-label-text ${this.getButtonCssClass()}`}
          role="combobox"
          aria-controls="options-list"
          aria-expanded=${(t=>null!=t?t:qt)(a?"false":this.getButton().ariaExpanded)}
        >
          ${this.multiple?(()=>{const t=this.value,e=Wt`<div>${this.placeholder||""}</div>`;if(null==t)return e;if(!Array.isArray(t))throw new Error("Selected options should be an array when multiple is true");return 0===t.length?e:Wt`
        <div class="selected-options-container">
          <div class="selected-options">
            ${t.map(t=>Wt` <span class="selected-tag">${this.getLabel(t)}</span> `)}
          </div>
          <span class="overflow-counter"></span>
        </div>
      `})():(()=>{var t;return Wt` <div>${null!==(t=this.getLabel(this.value))&&void 0!==t?t:this.placeholder}</div> `})()}
          <fds-icon icon="chevron-up"></fds-icon>
          <fds-icon icon="chevron-down"></fds-icon>
        </button>
        ${i}
      </div>
    `}setMultipleHeaderContent(){const t=this.renderRoot.querySelector(".selected-options-container"),e=this.renderRoot.querySelector(".selected-options"),i=this.renderRoot.querySelector(".overflow-counter");if(!t||!e||!i)return;const a=Array.from(e.querySelectorAll(".selected-tag"));let o=0;const s=t.clientWidth-30;let n=0;a.forEach(t=>{const e=t;n+=e.offsetWidth;const i=e.querySelector("fds-icon");i&&(n+=parseInt(i.size.value)),n>s?(e.classList.add("hidden"),o++):e.classList.remove("hidden")}),o>0?(i.classList.remove("hidden"),i.textContent=`+${o}`):(i.textContent="",i.classList.add("hidden"))}updated(){this.setMultipleHeaderContent()}handleKeypress(t,e){"Enter"===t.key&&this.handleSelect(e)}getButton(){const t=this.renderRoot.querySelector("button");if(null===t)throw new Error("Button element not found");return t}handleSelect(t){this.getButton().ariaExpanded="false",this.value=t,this.setValidity(),this.setFormValue(),this.dispatchEvent(new qo(t))}handleMultiSelect(t){const e=this.getValues();this.value=e.length>0?e:void 0,this.setValidity(),this.setFormValue(),this.dispatchEvent(new qo(t))}getLabel(t){if(!t)return null;if(Array.isArray(t)){if(0===t.length)return null;t=t[0]}const e=Wt`<span class="label">${t.label}</span>`;return t.icon?Wt`<span class="icon-label"><fds-icon .icon=${t.icon}></fds-icon>${e}</span>`:e}getValues(){var t;const e=t=>this.options.find(e=>e.label===t);let i=[];if(this.multiple){const t=this.renderRoot.querySelectorAll("fds-checkbox");i=Array.from(t).filter(t=>t.checked).map(t=>{if(null===t.labels||null===t.labels[0].textContent)return;const i=t.labels[0].textContent.trim();return e(i)}).filter(t=>void 0!==t)}else{const a=this.renderRoot.querySelectorAll("li"),o=Array.from(a).find(t=>"true"===t.getAttribute("aria-selected"));if(void 0!==o){const a=null===(t=o.textContent)||void 0===t?void 0:t.trim();if(void 0!==a){const t=e(a);i=t?[t]:[]}}}return structuredClone(i)}getButtonCssClass(){return this.error?"error":!this.value&&this.placeholder?"placeholder":""}getOptionCssClass(t){return this.value===t?"selected":""}checkValidity(){return this._internals.checkValidity()}reportValidity(){return this._internals.reportValidity()}get labels(){return this._internals.labels}get validity(){return this._internals.validity}get validationMessage(){return this._internals.validationMessage}setValidity(){const t=!!this.required&&void 0===this.value;this._internals.setValidity({valueMissing:t,customError:this.error},"Invalid state")}setFormValue(){const t=this.name;if(void 0!==t){const e=new FormData;this.getValues().forEach(i=>{i.value&&e.append(t,i.value.toString())}),this._internals.setFormValue(e)}}}Go.formAssociated=!0,Go.shadowRootOptions={...pe.shadowRootOptions,delegatesFocus:!0},Go.styles=[Vo,pt`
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

        background-color: ${zo};
        border: 1px solid ${Io};
      }

      button:disabled {
        cursor: default;
        background-color: ${Uo};
        color: ${jo};
      }

      button:disabled .chevron {
        color: ${jo};
      }

      button.placeholder {
        color: ${jo};
      }

      button.error {
        color: ${Ro};
        border: 3px solid ${Ro};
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
        background: ${Do};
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
        box-shadow: ${ue};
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
        color: ${Bo};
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

        background-color: ${zo};
        border-bottom: 1px solid ${Io};

        &.option-multiple {
          cursor: pointer;
          gap: 10px;
          flex-wrap: nowrap;
        }
      }

      .option:hover {
        /* TODO: what color? */
        background-color: ${No};
      }

      .option.selected {
        /* TODO: what color? */
        background-color: ${Lo};
      }
    `],Yo([Ho({type:Array})],Go.prototype,"options",void 0),Yo([Ho({type:Boolean})],Go.prototype,"disabled",void 0),Yo([Ho({type:Boolean})],Go.prototype,"error",void 0),Yo([Ho()],Go.prototype,"placeholder",void 0),Yo([Ho({type:Object})],Go.prototype,"value",void 0),Yo([Ho({type:Boolean})],Go.prototype,"multiple",void 0),Yo([Ho({type:Boolean})],Go.prototype,"required",void 0),Yo([Ho()],Go.prototype,"name",void 0);const Qo={"https://w3id.org/mobilitydcat-ap/mobility-theme/air-and-space-travel":[],"https://w3id.org/mobilitydcat-ap/mobility-theme/cycle-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/network-closures-diversions","https://w3id.org/mobilitydcat-ap/mobility-theme/network-detailed-attributes","https://w3id.org/mobilitydcat-ap/mobility-theme/network-geometry-and-lane-character"],"https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-traffic-signs-and-regulations":["https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/direction-of-travel-on-reversible-lanes","https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-overtaking-bans-on-heavy-goods-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/dynamic-speed-limits","https://w3id.org/mobilitydcat-ap/mobility-theme/lane-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/other-access-restrictions-and-traffic-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/other-temporary-traffic-management-measures-or-plans","https://w3id.org/mobilitydcat-ap/mobility-theme/road-closures-and-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-closures-and-access-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/filling-and-charging-stations":["https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-charging-points-for-electric-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-filling-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-charging-points","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-conditions-of-filling-stations"],"https://w3id.org/mobilitydcat-ap/mobility-theme/freight-and-logistics":["https://w3id.org/mobilitydcat-ap/mobility-theme/availability-of-delivery-areas","https://w3id.org/mobilitydcat-ap/mobility-theme/freight-delivery-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-delivery-areas"],"https://w3id.org/mobilitydcat-ap/mobility-theme/general-information-for-trip-planning-":["https://w3id.org/mobilitydcat-ap/mobility-theme/address-identifiers","https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-costs","https://w3id.org/mobilitydcat-ap/mobility-theme/parameters-needed-to-calculate-environmental-factors","https://w3id.org/mobilitydcat-ap/mobility-theme/points-of-interest","https://w3id.org/mobilitydcat-ap/mobility-theme/topographic-places"],"https://w3id.org/mobilitydcat-ap/mobility-theme/other":[],"https://w3id.org/mobilitydcat-ap/mobility-theme/parking-service-and-rest-area-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/bike-parking-locations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-parking-locations-and-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/park-and-ride-stops","https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/service-and-rest-area-locations-and-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/truck-parking-locations-and-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-accessibility-facilities","https://w3id.org/mobilitydcat-ap/mobility-theme/pedestrian-network-geometry"],"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-non-scheduled-transport":["https://w3id.org/mobilitydcat-ap/mobility-theme/accesibility-information-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/fares","https://w3id.org/mobilitydcat-ap/mobility-theme/locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/provider-data","https://w3id.org/mobilitydcat-ap/mobility-theme/reservation-and-purchase-options","https://w3id.org/mobilitydcat-ap/mobility-theme/service-areas-and-service-times"],"https://w3id.org/mobilitydcat-ap/mobility-theme/public-transport-scheduled-transport":["https://w3id.org/mobilitydcat-ap/mobility-theme/basic-commercial-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/basic-common-standard-fares","https://w3id.org/mobilitydcat-ap/mobility-theme/common-fare-products","https://w3id.org/mobilitydcat-ap/mobility-theme/connection-links","https://w3id.org/mobilitydcat-ap/mobility-theme/disruptions-delays-cancellations","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/hours-of-operation","https://w3id.org/mobilitydcat-ap/mobility-theme/network-topology-and-routes-lines","https://w3id.org/mobilitydcat-ap/mobility-theme/operational-calendar","https://w3id.org/mobilitydcat-ap/mobility-theme/passenger-classes","https://w3id.org/mobilitydcat-ap/mobility-theme/planned-interchanges-between-scheduled-services","https://w3id.org/mobilitydcat-ap/mobility-theme/purchase-information","https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-estimated-departure-and-arrival-times","https://w3id.org/mobilitydcat-ap/mobility-theme/special-fare-products","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-accessibility-and-paths-within-facility","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-geometry-and-map-layout","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-location-and-features","https://w3id.org/mobilitydcat-ap/mobility-theme/stop-facilities-status-of-features","https://w3id.org/mobilitydcat-ap/mobility-theme/timetables-static","https://w3id.org/mobilitydcat-ap/mobility-theme/transport-operators","https://w3id.org/mobilitydcat-ap/mobility-theme/vehicle-details"],"https://w3id.org/mobilitydcat-ap/mobility-theme/real-time-traffic-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/current-travel-times","https://w3id.org/mobilitydcat-ap/mobility-theme/expected-delays","https://w3id.org/mobilitydcat-ap/mobility-theme/location-and-length-of-queues","https://w3id.org/mobilitydcat-ap/mobility-theme/predicted-travel-times","https://w3id.org/mobilitydcat-ap/mobility-theme/speed","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-data-at-border-crossings-to-third-countries","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-volume","https://w3id.org/mobilitydcat-ap/mobility-theme/waiting-time-at-border-crossings-to-non-eu-member-states"],"https://w3id.org/mobilitydcat-ap/mobility-theme/road-events-and-conditions":["https://w3id.org/mobilitydcat-ap/mobility-theme/accidents-and-incidents","https://w3id.org/mobilitydcat-ap/mobility-theme/poor-road-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/road-weather-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/road-work-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/long-term-road-works","https://w3id.org/mobilitydcat-ap/mobility-theme/short-term-road-works"],"https://w3id.org/mobilitydcat-ap/mobility-theme/sharing-and-hiring-services":["https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-hiring-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/bike-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-hiring-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/car-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-availability","https://w3id.org/mobilitydcat-ap/mobility-theme/e-scooter-sharing-locations-and-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/environmental-standards-for-vehicles","https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods"],"https://w3id.org/mobilitydcat-ap/mobility-theme/static-road-network-data":["https://w3id.org/mobilitydcat-ap/mobility-theme/geometry","https://w3id.org/mobilitydcat-ap/mobility-theme/gradients","https://w3id.org/mobilitydcat-ap/mobility-theme/junctions","https://w3id.org/mobilitydcat-ap/mobility-theme/number-of-lanes","https://w3id.org/mobilitydcat-ap/mobility-theme/road-classification","https://w3id.org/mobilitydcat-ap/mobility-theme/road-width"],"https://w3id.org/mobilitydcat-ap/mobility-theme/static-traffic-signs-and-regulations":["https://w3id.org/mobilitydcat-ap/mobility-theme/bridge-access-conditions","https://w3id.org/mobilitydcat-ap/mobility-theme/other-static-traffic-signs","https://w3id.org/mobilitydcat-ap/mobility-theme/other-traffic-regulations","https://w3id.org/mobilitydcat-ap/mobility-theme/permanent-access-restrictions","https://w3id.org/mobilitydcat-ap/mobility-theme/speed-limits","https://w3id.org/mobilitydcat-ap/mobility-theme/traffic-circulation-plans","https://w3id.org/mobilitydcat-ap/mobility-theme/tunnel-access-conditions"],"https://w3id.org/mobilitydcat-ap/mobility-theme/toll-information":["https://w3id.org/mobilitydcat-ap/mobility-theme/applicable-road-user-charges-and-payment-methods","https://w3id.org/mobilitydcat-ap/mobility-theme/identification-of-tolled-roads","https://w3id.org/mobilitydcat-ap/mobility-theme/location-of-tolling-stations","https://w3id.org/mobilitydcat-ap/mobility-theme/payment-methods-for-tolls"],"https://w3id.org/mobilitydcat-ap/mobility-theme/waterways-and-water-bodies":[]},Zo=new Set(Object.keys(Qo));function Ko(t){return"string"==typeof t&&Zo.has(t)}new Set(Object.values(Qo).flat());const Jo={_subcategoryOptions:[],initialize(){y.apply(this);const t=this._getSubcategoryField();this._subcategoryOptions=t instanceof HTMLSelectElement?Array.from(t.options).filter(t=>t.value).map(t=>({label:t.text.trim(),value:t.value})):[...t?.options??[]],this.el.on("select change","#field-mobility_theme",this._onCategoriesChanged),this._showSubcategoriesOf(this._selectedValues(this._getCategoryField()))},_getCategoryField(){return this.$("#field-mobility_theme")[0]},_getSubcategoryField(){return this.$("#field-mobility_theme_sub")[0]},_selectedValues(t){if(t instanceof HTMLSelectElement)return Array.from(t.selectedOptions).map(t=>t.value).filter(t=>t);const e=t?.value;return Array.isArray(e)?e.map(t=>t.value):e?[e.value]:[]},_onCategoriesChanged(){this._showSubcategoriesOf(this._selectedValues(this._getCategoryField()))},_showSubcategoriesOf(t){const e=new Set(t.filter(Ko).flatMap(t=>Qo[t])),i=this._subcategoryOptions.filter(t=>e.has(t.value)),a=this._getSubcategoryField();if(!a)return;const o=new Set(this._selectedValues(a).filter(t=>e.has(t)));if(a instanceof HTMLSelectElement)a.replaceChildren(...i.map(t=>new Option(t.label,t.value,o.has(t.value),o.has(t.value))));else{a.options=i;const t=i.filter(t=>o.has(t.value));a.value=t.length>0?t:void 0,a.updateComplete.then(()=>a.setFormValue())}$(a).closest(".form-group").toggle(i.length>0)}};ckan.module("digitraffic_core_dataset_form_wrapper",Jo);const Xo={initialize(){y.apply(this);const t=window.matchMedia("(min-width: 768px)");t.addEventListener("change",this._handleMediaQueryChange),this._handleMediaQueryChange(t)},_handleMediaQueryChange(t){const e=$('[data-form-layout-wrapper="left"]'),i=$('[data-form-layout-wrapper="right"]'),a=e.length>0,o=i.length>0;if(t.matches){if(!a&&!o){const t=$(".left-1, .left-2"),e=$(".right-1, .right-2"),i="display: flex; flex-wrap: nowrap; gap: 1rem; flex-direction: column;",a=document.createElement("div"),o=document.createElement("div");a.setAttribute("data-form-layout-wrapper","left"),o.setAttribute("data-form-layout-wrapper","right"),a.style=i+" grid-area: left-1-start / left-1-start / left-2-end / left-2-end;",t.wrapAll(a),o.style=i+" grid-area: right-1-start / right-1-start / right-2-end / right-2-end;",e.wrapAll(o)}}else a&&o&&(e.children().unwrap(),i.children().unwrap())}};ckan.module("digitraffic_core_form_layout",Xo);const ts={options:{is_url:!1,is_upload:!1,field_upload:"image_upload",field_url:"image_url",field_clear:"clear_upload",field_name:"name",upload_label:"",previous_upload:!1},field_url:$(),field_image:$(),field_url_input:$(),field_name:$(),field_clear:$(),label_location:$(),button_url:$(),button_upload:$(),fields:$(),is_data_resource:!1,previousUpload:!1,_nameIsDirty:!1,input:$(),initialize(){y.apply(this);const t=this.options,e='input[name="'+t.field_upload+'"]',i='input[name="'+t.field_url+'"]',a='input[name="'+t.field_clear+'"]',o='input[name="'+t.field_name+'"]';this.input=$(e,this.el),this.field_url=$(i,this.el).parents(".form-group"),this.field_image=this.input.parents(".form-group"),this.field_url_input=$("input",this.field_url),this.field_name=this.el.parents("form").find(o),this.label_location=$('label[for="field-image-url"]'),this.is_data_resource="url"===this.options.field_url&&"upload"===this.options.field_upload,this.previousUpload=this.options.previous_upload;const s=$(a,this.el);s.length>0&&s.parents(".form-group").remove(),this.field_clear=$('<input type="hidden" name="'+t.field_clear+'">').appendTo(this.el),this.button_upload=$('<a href="javascript:;" class="btn btn-secondary"><i class="fa fa-cloud-upload"></i>'+this._("Upload")+"</a>").insertAfter(this.input),this.previousUpload&&$('<div class="error-inline"><i class="fa fa-warning"></i> '+this._("Please select the file to upload again")+"</div>").appendTo(this.field_image);const n=this._("Remove");if($('<a href="javascript:;" class="btn btn-danger btn-remove-url">'+n+"</a>").prop("title",n).on("click",this._onRemove).insertBefore(this.field_url_input),$('label[for="field-image-upload"]').text(t.upload_label||this._("Image")),this.input.on("mouseover",this._onInputMouseOver).on("mouseout",this._onInputMouseOut).on("change",this._onInputChange).prop("title",this._("Upload a file on your computer")).css("width",this.button_upload.outerWidth()??0),this.fields=$("<i />").add(this.button_upload).add(this.input).add(this.field_url).add(this.field_image),this.field_name.on("change",this._onModifyName),this.field_name.val()&&(this._nameIsDirty=!0),t.is_url)this._showOnlyFieldUrl(),this._updateUrlLabel(this._("URL"));else if(t.is_upload){this._showOnlyFieldUrl(),this.field_url_input.prop("readonly",!0);const t=this._fileNameFromUpload(String(this.field_url_input.val())??"");this.field_url_input.val(t),this._updateUrlLabel(this._("File"))}else this._showOnlyButtons()},_fileNameFromUpload:function(t){return/^\/base\/images/.test(t)?t:t=(t=(t=t.substring(0,-1===t.indexOf("#")?t.length:t.indexOf("#"))).substring(0,-1===t.indexOf("?")?t.length:t.indexOf("?"))).substring(t.lastIndexOf("/")+1,t.length)},_updateUrlLabel:function(t){this.is_data_resource&&this.label_location.text(t)},_onRemove:function(){this._showOnlyButtons(),this.field_url_input.val(""),this.field_url_input.prop("readonly",!1),this.field_clear.val("true")},_onInputChange:function(){let t=this.input.val()??"".split(/^C:\\fakepath\\/).pop()??"";const e=!!document.DOCUMENT_NODE,i=!e&&!!window.StyleMedia;if(e||i){const e=String(t).match(/[^\\\/]+$/);t=e?e[0]:String(t)}this.field_url_input.val(t),this.field_url_input.prop("readonly",!0),this.field_clear.val(""),this._showOnlyFieldUrl(),this._autoName(String(t)),this._updateUrlLabel(this._("File"))},_showOnlyButtons:function(){this.fields.hide(),this.button_upload.add(this.field_image).add(this.input).show()},_showOnlyFieldUrl:function(){this.fields.hide(),this.field_url.show()},_onInputMouseOver:function(){this.button_upload.addClass("hover")},_onInputMouseOut:function(){this.button_upload.removeClass("hover")},_onModifyName:function(){this._nameIsDirty=!0},_onFromWebBlur:function(){const t=this.field_url_input.val()??"",e=String(t).match(/([^\/]+)\/?$/);e&&e[1]&&this._autoName(e[1])},_autoName:function(t){this._nameIsDirty||this.field_name.val(t)}};ckan.module("digitraffic_image_upload",ts);const es={initialize(){y.apply(this)}};ckan.module("digitraffic_core_iri_fragment_inputs",es);const is={initialize(){y.apply(this);const t=this._getForm(),e=this._getFormInput(),i=this._getLanguageDropdown(),a=this._getLanguageOptions();i.on("click",this._toggleLanguageDropdownMouseOpen),i.on("keydown",this._toggleLanguageDropdownKeyboardOpen),a.each((i,a)=>{const o=$(a);o.on("click",()=>this._submitFormMouse(o,e,t)),o.on("keydown",i=>this._submitFormKeyboard(i,o,e,t))})},_toggleLanguageDropdownMouseOpen(t){t.target&&t.target.classList.toggle("open")},_toggleLanguageDropdownKeyboardOpen(t){"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),t.target&&t.target.classList.toggle("open"))},_submitFormMouse(t,e,i){const a=t.attr("data-value");e&&a&&e.val(a),i&&i.trigger("submit")},_submitFormKeyboard(t,e,i,a){if("Enter"===t.key||" "===t.key){const t=e.attr("data-value");i&&t&&i.val(t),a&&a.trigger("submit")}},_getForm(){return this.$("#language-menu-form")},_getFormInput(){return this.$("#language-option-hidden")},_getLanguageDropdown(){return this.$(".custom-language-dropdown")},_getLanguageOptions(){return this.$(".custom-language-option")}};ckan.module("digitraffic_core_language_menu",is);const as={initialize(){y.apply(this);this._getToggleButtons().children(".language-toggle-button").each((t,e)=>{const i=$(e),a=i.attr("id");i.on("click",t=>{t.preventDefault();this.$(`#field-${a}`).parent().parent().removeClass("hidden"),i.addClass("hidden")})});this._getCloseButtons().each((t,e)=>{const i=$(e),a=i.attr("id");i.on("click",t=>{t.preventDefault();$(`#${a}.language-toggle-button`).removeClass("hidden"),i.parent().parent().addClass("hidden");this.$(`#field-${a}`).val("")})})},_getToggleButtons(){return this.$(".language-toggle-buttons")},_getCloseButtons(){return this.$(".hide-language-input")}};ckan.module("digitraffic_core_language_toggle_buttons",as);
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */
const os=(t,e,i=[])=>{const a=document.createElementNS("http://www.w3.org/2000/svg",t);return Object.keys(e).forEach(t=>{a.setAttribute(t,String(e[t]))}),i.length&&i.forEach(t=>{const e=os(...t);a.appendChild(e)}),a};
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */
const ss={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};
/**
   * @license lucide v0.473.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   */var ns=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};const rs={"alert-circle":["svg",ss,[["circle",{cx:"12",cy:"12",r:"10"}],["line",{x1:"12",x2:"12",y1:"8",y2:"12"}],["line",{x1:"12",x2:"12.01",y1:"16",y2:"16"}]]],"alert-triangle":["svg",ss,[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"}],["path",{d:"M12 9v4"}],["path",{d:"M12 17h.01"}]]],"chevron-down":["svg",ss,[["path",{d:"m6 9 6 6 6-6"}]]],"chevron-right":["svg",ss,[["path",{d:"m9 18 6-6-6-6"}]]],"chevron-up":["svg",ss,[["path",{d:"m18 15-6-6-6 6"}]]],menu:["svg",ss,[["line",{x1:"4",x2:"20",y1:"12",y2:"12"}],["line",{x1:"4",x2:"20",y1:"6",y2:"6"}],["line",{x1:"4",x2:"20",y1:"18",y2:"18"}]]],pencil:["svg",ss,[["path",{d:"M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z"}],["path",{d:"m15 5 4 4"}]]],plus:["svg",ss,[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]]],"plus-circle":["svg",ss,[["circle",{cx:"12",cy:"12",r:"10"}],["path",{d:"M8 12h8"}],["path",{d:"M12 8v8"}]]],"trash-2":["svg",ss,[["path",{d:"M3 6h18"}],["path",{d:"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"}],["path",{d:"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"}],["line",{x1:"10",x2:"10",y1:"11",y2:"17"}],["line",{x1:"14",x2:"14",y1:"11",y2:"17"}]]],x:["svg",ss,[["path",{d:"M18 6 6 18"}],["path",{d:"m6 6 12 12"}]]],settings:["svg",ss,[["path",{d:"M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"}],["circle",{cx:"12",cy:"12",r:"3"}]]],"check-circle":["svg",ss,[["path",{d:"M21.801 10A10 10 0 1 1 17 3.335"}],["path",{d:"m9 11 3 3L22 4"}]]],"chevrons-left-right-ellipsis":["svg",ss,[["path",{d:"m18 8 4 4-4 4"}],["path",{d:"m6 8-4 4 4 4"}],["path",{d:"M8 12h.01"}],["path",{d:"M12 12h.01"}],["path",{d:"M16 12h.01"}]]],"message-circle":["svg",ss,[["path",{d:"M7.9 20A9 9 0 1 0 4 16.1L2 22Z"}]]]};class ls extends pe{constructor(){super(...arguments),this.size=v}render(){if(!this.icon||!rs[this.icon])return console.error(`invalid icon: '${this.icon}'`),null;const t=(([t,e,i])=>os(t,e,i))(rs[this.icon]);return t.setAttribute("width",this.size.value),t.setAttribute("height",this.size.value),t}}ls.styles=pt`
    :host {
      display: inline-flex;
    }
  `,ns([Ho()],ls.prototype,"size",void 0),ns([Ho()],ls.prototype,"icon",void 0),customElements.define("fds-icon",ls);var ds=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};class hs extends pe{constructor(){super(),this.label="",this.disabled=!1,this.checked=!1,this.value="on",this._internals=this.attachInternals(),this.addEventListener("click",t=>{var e;if(t.target===this){t.preventDefault(),t.stopPropagation();const i=null===(e=this.shadowRoot)||void 0===e?void 0:e.getElementById("checkbox");i&&i.click()}})}firstUpdated(){this.tabIndex=0,this.setValidity()}render(){return Wt`
      <input
        type="checkbox"
        id="checkbox"
        .disabled=${this.disabled}
        .checked="${this.checked}"
        .value="${this.value}"
        @change=${this.handleSelect}
        @click=${t=>{t.stopPropagation()}}
      />
      ${this.label&&Wt`<label for="checkbox" class="ui-label-text">${this.label}</label>`}
    `}handleSelect(){this.disabled||(this.checked=!this.checked,this.setValidity(),this.setFormValue(),setTimeout(()=>{this.dispatchEvent(new CustomEvent("select",{detail:this.checked}))}))}checkValidity(){return this._internals.checkValidity()}reportValidity(){return this._internals.reportValidity()}get validity(){return this._internals.validity}get labels(){return this._internals.labels}get validationMessage(){return this._internals.validationMessage}setValidity(){var t;const e=null===(t=this.shadowRoot)||void 0===t?void 0:t.getElementById("checkbox");this._internals.setValidity(e.validity,e.validationMessage,e)}setFormValue(){if(this.checked){void 0!==this.name&&this._internals.setFormValue(this.value.toString())}else this._internals.setFormValue(null)}}hs.formAssociated=!0,hs.shadowRootOptions={...pe.shadowRootOptions,delegatesFocus:!0},hs.styles=[Vo,pt`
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
        border: 2px solid ${Oo};
        border-radius: ${ge};
      }

      #checkbox:checked::before {
        border-color: ${Lo};
        background-image: url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAiIGhlaWdodD0iOCIgdmlld0JveD0iMCAwIDEwIDgiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxwYXRoIGQ9Ik0zLjM4Nzc2IDcuNDAzM0wwLjE0NjA2NiA0LjE2MTYxQy0wLjA0ODY4ODcgMy45NjY4NSAtMC4wNDg2ODg3IDMuNjUxMDggMC4xNDYwNjYgMy40NTYzMUwwLjg1MTM0OSAyLjc1MUMxLjA0NjEgMi41NTYyMyAxLjM2MTkgMi41NTYyMyAxLjU1NjY1IDIuNzUxTDMuNzQwNDEgNC45MzQ3NEw4LjQxNzc4IDAuMjU3Mzk0QzguNjEyNTQgMC4wNjI2Mzk0IDguOTI4MzMgMC4wNjI2Mzk0IDkuMTIzMDggMC4yNTczOTRMOS44MjgzNyAwLjk2MjY5NkMxMC4wMjMxIDEuMTU3NDUgMTAuMDIzMSAxLjQ3MzIyIDkuODI4MzcgMS42NjhMNC4wOTMwNiA3LjQwMzMyQzMuODk4MjkgNy41OTgwOCAzLjU4MjUxIDcuNTk4MDggMy4zODc3NiA3LjQwMzNWNy40MDMzWiIgZmlsbD0id2hpdGUiLz4KPC9zdmc+Cg==');
        background-color: ${Lo};
        background-repeat: no-repeat;
        background-position: center;
      }

      #checkbox:disabled::before,
      #checkbox:disabled + label {
        cursor: default;
        color: ${jo};
      }

      #checkbox:disabled::before {
        border-color: ${jo};
      }

      #checkbox:disabled#checkbox:checked::before {
        background-color: ${jo};
      }
    `],ds([Ho()],hs.prototype,"label",void 0),ds([Ho({type:Boolean})],hs.prototype,"disabled",void 0),ds([Ho({type:Boolean})],hs.prototype,"checked",void 0),ds([Ho()],hs.prototype,"value",void 0),ds([Ho()],hs.prototype,"name",void 0),customElements.define("fds-checkbox",hs),customElements.define("fds-dropdown",Go);const ps={initialize(){y.apply(this);const t=this._getOptionValues();customElements.whenDefined("fds-dropdown").then(()=>{const e=document.createElement("fds-dropdown");e.options=this._optionValuesToFdsDropdownOptions(t),e.value=this._optionValuesToFdsDropdownOptions(t.filter(t=>t.selected)),e.multiple=!0,e.setAttribute("id",this.el[0].id),this.el[0].name&&e.setAttribute("name",this.el[0].name),this.el.replaceWith(e)})},_getOptionValues(){return this.$("option").toArray().map(t=>{if(null===t.textContent)throw new Error("Option element does not have text content");const e=t.textContent.trim();if(""!==e)return{label:e,value:t.value,selected:""===t.getAttribute("selected")}}).filter(t=>void 0!==t)},_optionValuesToFdsDropdownOptions:t=>t.map(t=>({label:t.label,value:t.value}))};ckan.module("digitraffic_core_multi_select",ps);const cs={...f(),_getMenuController(){return this.el.find(".nav-dropdown-button")},_getMenu(){return this.el.find(".nav-dropdown-menu")}};ckan.module("digitraffic_core_nav_dropdown",cs);const gs={initialize(){y.apply(this),this._kindSelect().on("change",this._showPersonFields),this._showPersonFields()},_kindSelect(){return this.el.find('select[name="contact_point_type"]')},_showPersonFields(){const t="http://www.w3.org/2006/vcard/ns#Individual"===this._kindSelect().val();this.el.find("[data-person-only]").toggleClass("d-none",!t)}};ckan.module("organization-contact-form",gs);const us={_organizationId:"",_contactsUrls:{},_loads:0,initialize(){y.apply(this);const t=this.el[0];if(!document.body.contains(t))return;this._organizationId=t.dataset.organizationId??"",this._contactsUrls=JSON.parse(t.dataset.contactsUrls??"{}");const e=this._ownerSelect();0!==e.length&&(this._loadContactsOf(String(e.val()??"")),e.on("change",()=>{this._loadContactsOf(String(e.val()??""))}),document.addEventListener("visibilitychange",()=>{"visible"===document.visibilityState&&this._loadContactsOf(this._organizationId)}))},_ownerSelect:()=>$('select[name="owner_org"]'),async _loadContactsOf(t){const e=this.el[0],i=e.dataset.contactsApi,a=++this._loads;if(t!==this._organizationId){const i=e.querySelector('option[value=""]');e.replaceChildren(...i?[i]:[]),this._organizationId=t,this.el.closest(".form-group").find("[data-organization-contact-none]").addClass("d-none")}if(i&&t&&document.body.contains(e))try{const e=await fetch(`${i}?organization_id=${encodeURIComponent(t)}`,{credentials:"same-origin"}),o=e.ok?await e.json():null;o?.success&&a===this._loads&&this._showContacts(o.result)}catch{}},_showContacts(t){const e=this.el[0],i=e.value,a=e.querySelector('option[value=""]');e.replaceChildren(...a?[a]:[],...t.map(t=>new Option((t=>t.affiliation_title?`${t.fn}, ${t.affiliation_title} <${t.has_email}>`:`${t.fn} <${t.has_email}>`)(t),t.id))),e.value=t.some(t=>t.id===i)?i:"",this._showNoContactsNotice()},_showNoContactsNotice(){const t=this.el.closest(".form-group").find("[data-organization-contact-none]"),e=t.find("[data-organization-contact-manage]"),i=null!==this.el[0].querySelector('option:not([value=""])');t.toggleClass("d-none",i||!this._organizationId);const a=this._contactsUrls[this._organizationId];e.toggleClass("d-none",!a),e.attr("href",a??"#")}};ckan.module("organization-contact-select",us);const ys={START_TIMESTAMP_TZ_CSS_QUERY:"#field-start_timestamp-tz",END_TIMESTAMP_TZ_CSS_QUERY:"#field-end_timestamp-tz",initialize(){y.apply(this);const t=this._getStartTimestampTZ(),e=this._getEndTimestampTZ();this._moveToEnd(t),t.find(this.START_TIMESTAMP_TZ_CSS_QUERY).on("change",t=>{const i=t.target.value;e.find(this.END_TIMESTAMP_TZ_CSS_QUERY).val(i)}),e.hide(),this._showNecessityLabels()},_getStartTimestampTZ(){return this.$(".datetime-row").find(".datetime-field").has(this.START_TIMESTAMP_TZ_CSS_QUERY)},_getEndTimestampTZ(){return this.$(".datetime-row").find(".datetime-field").has(this.END_TIMESTAMP_TZ_CSS_QUERY)},_moveToEnd(t){t.appendTo(this.el)},_showNecessityLabels(){const t=this.$(".hide-necessity");t.length&&t.removeClass("hide-necessity")}};ckan.module("digitraffic_core_temporal_coverage",ys);
/**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */
const fs=1;let ms=class{constructor(t){}get _$AU(){return this._$AM._$AU}_$AT(t,e,i){this._$Ct=t,this._$AM=e,this._$Ci=i}_$AS(t,e){return this.update(t,e)}update(t,e){return this.render(...e)}};
/**
   * @license
   * Copyright 2018 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   */const vs="important",bs=" !"+vs,_s=(t=>(...e)=>({_$litDirective$:t,values:e}))(class extends ms{constructor(t){var e;if(super(t),t.type!==fs||"style"!==t.name||(null===(e=t.strings)||void 0===e?void 0:e.length)>2)throw Error("The `styleMap` directive must be used in the `style` attribute and must be the only part in the attribute.")}render(t){return Object.keys(t).reduce((e,i)=>{const a=t[i];return null==a?e:e+`${i=i.includes("-")?i:i.replace(/(?:^(webkit|moz|ms|o)|)(?=[A-Z])/g,"-$&").toLowerCase()}:${a};`},"")}update(t,[e]){const{style:i}=t.element;if(void 0===this.ht){this.ht=new Set;for(const t in e)this.ht.add(t);return this.render(e)}this.ht.forEach(t=>{null==e[t]&&(this.ht.delete(t),t.includes("-")?i.removeProperty(t):i[t]="")});for(const t in e){const a=e[t];if(null!=a){this.ht.add(t);const e="string"==typeof a&&a.endsWith(bs);t.includes("-")||e?i.setProperty(t,e?a.slice(0,-11):a,e?vs:""):i[t]=a}}return Yt}});var ws,$s,xs=function(t,e,i,a){var o,s=arguments.length,n=s<3?e:null===a?a=Object.getOwnPropertyDescriptor(e,i):a;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(t,e,i,a);else for(var r=t.length-1;r>=0;r--)(o=t[r])&&(n=(s<3?o(n):s>3?o(e,i,n):o(e,i))||n);return s>3&&n&&Object.defineProperty(e,i,n),n};!function(t){t.primary="primary",t.secondary="secondary"}(ws||(ws={})),function(t){t.left="left",t.right="right"}($s||($s={}));class Es extends pe{constructor(){super(...arguments),this.variant=ws.primary,this.items=[],this.verticalMenuNavText="",this.verticalMenuThreshold=768,this._open=!1}connectedCallback(){super.connectedCallback(),ct(this.shadowRoot,[Es.cssVariables,Vo,Es.collapsedNavigationStyles,this.desktopStyles()])}render(){const t=this.items.filter(t=>t.position===$s.right),e=this.items.filter(t=>t.position!==$s.right);return Wt` <div class="navigation-wrapper">
      <div class="navigation navigation--${this.variant} ui-label-text">
        ${this.variant===ws.primary?Wt` <div class="navigation__header">
              <slot></slot>
            </div>`:qt}
        <ul class="navigation__body ${this._open?"navigation__open":""}">
          ${e.map(t=>this.renderItem(t)).concat(t.map((t,e)=>this.renderItem(t,0===e?"item__first-right":"")))}
        </ul>
        <div class="navigation__button-wrapper">${this.renderNavigationButton()}</div>
      </div>
    </div>`}renderNavigationButton(){let t;switch(this.variant){case ws.primary:t=this._open?Wt`<fds-icon icon="chevron-up"></fds-icon>`:Wt`<fds-icon icon="chevron-down"></fds-icon>`;break;case ws.secondary:t=Wt`<fds-icon icon="menu"></fds-icon>`}return Wt`
      <button
        class="navigation__button navigation__button--${this.variant}"
        type="button"
        @click=${this.handleNavigationClick}
      >
        <span class="navigation__label ui-label-text">${this.verticalMenuNavText}</span>
        ${t}
      </button>
    `}handleNavigationClick(){this._open=!this._open}renderItem(t,e=""){var i;const a=null!==(i=t.verticalMenuOrder)&&void 0!==i?i:0;return Wt` <li
      @click=${()=>this.handleSelect(t)}
      class="item ${this.selected===t?"item--active":""} ${e}"
      style=${_s({order:a})}
    >
      <div class="item__label">
        ${t.icon&&Wt`<fds-icon class="item__icon" .icon="${t.icon}"></fds-icon>`}
        <span>${t.label}</span>
      </div>
    </li>`}handleSelect(t){this.selected=t,this.dispatchEvent(new CustomEvent("select",{detail:t}))}desktopStyles(){return pt`
      @container navigation-wrapper (min-width: ${ht(this.verticalMenuThreshold)}px) {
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
          border-bottom: var(--element-vertical-padding--primary) solid ${zo};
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
    `}}Es.cssVariables=pt`
    :host {
      --element-vertical-padding--primary: 9px;
      --element-vertical-padding--secondary: 16px;
      --element-horizontal-padding--primary: 20px;
      --item-border-bottom-width--secondary: 3px;
    }
  `,Es.collapsedNavigationStyles=pt`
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
      background-color: ${Oo};
      color: ${zo};
    }

    .navigation--primary .item:hover {
      color: ${jo};
    }

    .navigation--primary .navigation__open .item--active .item__label:after {
      content: '';
      position: relative;
      align-self: center;
      height: 0;
      margin-left: auto;
      border-top: 6px solid transparent;
      border-bottom: 6px solid transparent;
      border-right: var(--element-vertical-padding--primary) solid ${zo};
    }

    .navigation--secondary {
      background-color: ${zo};
      border-bottom: 1px solid ${Oo};
    }

    .navigation--secondary .item {
      border-bottom: 1px solid ${Do};
    }

    .navigation--secondary .item:hover {
      color: ${jo};
    }

    .navigation__open {
      height: auto;
      width: 100%;
      visibility: visible;
      opacity: 1;
      overflow-y: visible;
      margin-left: 0;
      margin-top: 0;

      border-top: 1px solid ${Do};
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
      background-color: ${Oo};
      color: ${zo};
      padding: var(--element-vertical-padding--primary);
    }

    .navigation__button--primary:hover {
      color: ${jo};
    }

    .navigation__button--secondary {
      background-color: ${zo};
      color: ${Oo};
      padding: var(--element-vertical-padding--secondary);
    }

    .navigation__button--secondary:hover {
      color: ${jo};
    }

    .navigation__label {
      margin-right: 10px;
    }
  `,Es.styles=[Es.cssVariables,Vo,Es.collapsedNavigationStyles],xs([Ho()],Es.prototype,"variant",void 0),xs([Ho()],Es.prototype,"items",void 0),xs([Ho()],Es.prototype,"selected",void 0),xs([Ho({attribute:"vertical-menu-nav-text"})],Es.prototype,"verticalMenuNavText",void 0),xs([Ho({type:Number,attribute:"vertical-menu-threshold"})],Es.prototype,"verticalMenuThreshold",void 0),xs([function(t){return Ho({...t,state:!0})}()],Es.prototype,"_open",void 0),customElements.define("fds-navigation",Es);const ks={initialize:function(){const t={label:"Digitraffic",value:"digitraffic",url:"https://www.digitraffic.fi/"},e=[{label:"Liikennetilanne",value:"liikennetilanne",url:"https://liikennetilanne.fintraffic.fi/"},{label:"Palauteväylä",value:"palautevayla",url:"https://www.palautevayla.fi/aspa?lang=fi"},{label:"Junalähdöt",value:"junalahdot",url:"https://junalahdot.fintraffic.fi/"},{label:"Fintraffic Mobiili",value:"fintraffic-mobiili",url:"https://www.fintraffic.fi/fi/mobiili"},{label:"Fintraffic Matka",value:"fintraffic-matka",url:"https://matka.fintraffic.fi/"},{label:"Fintraffic Sky",value:"fintraffic-sky",url:"https://sky.fintraffic.fi/"},t,{label:"Digitransit",value:"digitransit",url:"https://digitransit.fi/"},{label:"NAP",value:"nap",url:"https://finap.fi/#/"}];customElements.whenDefined("fds-navigation").then(()=>{const i=document.createElement("fds-navigation");i.setAttribute("vertical-menu-threshold","1225"),i.innerHTML='\n      <a href="https://www.fintraffic.fi/fi">\n              <svg viewBox="0 0 253 42" style="height: 18px">\n                  <use href="/assets/fintraffic_horizontal_white.svg#fintraffic_horizontal_white"></use>\n              </svg>\n          </a>';i.variant=ws.primary,i.items=e,i.selected=t,i.verticalMenuNavText="Services",i.addEventListener("select",e=>{const i=e.detail;window.open(i.url,"_blank"),e.target instanceof Es&&(e.target.selected=t)}),this.el.replaceWith(i)})}};ckan.module("digitraffic_core_top_navigation",ks);const As={...f(),_getMenuController:()=>$("#user-action-select"),_getMenu:()=>$("#user-action-list")};ckan.module("digitraffic_core_user_actions",As),document.addEventListener("shown.bs.popover",function(t){if(!t?.target)return void console.warn("Popover shown event has no target");const e=t.target.getAttribute("aria-describedby"),a=document.getElementById(e),o=i.Popover.getInstance(a);$(a).find(".popover-close-button").on("click",()=>{o?.hide()})}),jQuery(function(){$(".js-disabled").removeClass("js-disabled"),u({icons:{ExternalLink:d,User:g,Menu:c,Globe:h,ChevronDown:r,ChevronUp:l,Mail:p}})})}(bootstrap);
