use proc_macro::TokenStream;
use quote::quote;
use syn::{Data, DeriveInput, Fields, Ident, PathArguments, Type, parse_macro_input};

/// Generates a handle struct for a struct of `PropertyOwner`s.
///
/// ```ignore
/// #[derive(Properties)]
/// #[properties(handle = PlayerHandleProperties)]
/// struct PlayerOwnerProperties {
///     volume: PropertyOwner<f64>,
/// }
/// ```
///
/// Generates:
/// - `pub struct PlayerHandleProperties { pub volume: Property<f64> }`
/// - `PlayerOwnerProperties::handle(&self) -> PlayerHandleProperties`
///
/// Doc comments on the struct and its fields are copied to the handle struct.
#[proc_macro_derive(Properties, attributes(properties))]
pub fn derive_properties(input: TokenStream) -> TokenStream {
    let kind = Kind {
        attr: "properties",
        derive: "Properties",
        owner_ty: "PropertyOwner",
        handle_ty: quote! { ::ignis_core::property::Property },
        return_fn: quote! { return_property },
    };

    let input = parse_macro_input!(input as DeriveInput);

    match expand(input, &kind) {
        Ok(tokens) => tokens.into(),
        Err(e) => e.to_compile_error().into(),
    }
}

/// Generates a handle struct for a struct of `EventOwner`s.
///
/// ```ignore
/// #[derive(Events)]
/// #[events(handle = MprisServiceEvents)]
/// struct MprisServiceOwnerEvents {
///     player_added: EventOwner<PlayerHandle>,
/// }
/// ```
///
/// Generates:
/// - `pub struct MprisServiceEvents { pub player_added: Event<PlayerHandle> }`
/// - `MprisServiceOwnerEvents::handle(&self) -> MprisServiceEvents`
///
/// Doc comments on the struct and its fields are copied to the handle struct.
#[proc_macro_derive(Events, attributes(events))]
pub fn derive_events(input: TokenStream) -> TokenStream {
    let kind = Kind {
        attr: "events",
        derive: "Events",
        owner_ty: "EventOwner",
        handle_ty: quote! { ::ignis_core::event::Event },
        return_fn: quote! { return_event },
    };

    let input = parse_macro_input!(input as DeriveInput);

    match expand(input, &kind) {
        Ok(tokens) => tokens.into(),
        Err(e) => e.to_compile_error().into(),
    }
}

/// Describes what a derive macro operates on.
struct Kind {
    /// Name of the helper attribute, e.g. `properties`.
    attr: &'static str,
    /// Name of the derive macro, used in error messages.
    derive: &'static str,
    /// Type of the owner struct's fields, e.g. `PropertyOwner`.
    owner_ty: &'static str,
    /// Type of the handle struct's fields, e.g. `::ignis_core::property::Property`.
    handle_ty: proc_macro2::TokenStream,
    /// Method of `owner_ty` which returns `handle_ty`.
    return_fn: proc_macro2::TokenStream,
}

fn expand(input: DeriveInput, kind: &Kind) -> syn::Result<proc_macro2::TokenStream> {
    let owner = &input.ident;
    let attr_name = kind.attr;
    let derive = kind.derive;

    let mut handle: Option<Ident> = None;

    for attr in input.attrs.iter().filter(|a| a.path().is_ident(attr_name)) {
        attr.parse_nested_meta(|meta| {
            if meta.path.is_ident("handle") {
                handle = Some(meta.value()?.parse()?);
                Ok(())
            } else {
                Err(meta.error("expected `handle`"))
            }
        })?;
    }

    let handle = handle.ok_or_else(|| {
        syn::Error::new_spanned(
            owner,
            format!("missing #[{attr_name}(handle = ...)] attribute"),
        )
    })?;

    let fields = match &input.data {
        Data::Struct(data) => match &data.fields {
            Fields::Named(fields) => &fields.named,
            _ => {
                return Err(syn::Error::new_spanned(
                    owner,
                    format!("{derive} can only be derived for structs with named fields"),
                ));
            }
        },
        _ => {
            return Err(syn::Error::new_spanned(
                owner,
                format!("{derive} can only be derived for structs"),
            ));
        }
    };

    let handle_ty = &kind.handle_ty;
    let return_fn = &kind.return_fn;

    let mut handle_fields = Vec::new();
    let mut handle_inits = Vec::new();

    for field in fields {
        let name = field.ident.as_ref().unwrap();
        let args = generic_args(&field.ty, kind.owner_ty)?;
        let docs: Vec<_> = field
            .attrs
            .iter()
            .filter(|a| a.path().is_ident("doc"))
            .collect();

        handle_fields.push(quote! {
            #(#docs)*
            pub #name: #handle_ty #args
        });
        handle_inits.push(quote! { #name: self.#name.#return_fn() });
    }

    let handle_docs = input.attrs.iter().filter(|a| a.path().is_ident("doc"));

    Ok(quote! {
        #(#handle_docs)*
        #[derive(Clone)]
        pub struct #handle {
            #(#handle_fields,)*
        }

        impl #owner {
            /// Returns a handle exposing the public side of each field.
            pub fn handle(&self) -> #handle {
                #handle {
                    #(#handle_inits,)*
                }
            }
        }
    })
}

/// Returns the generic arguments of `ty` if its name is `expected`, e.g. `<T, A>` of
/// `PropertyOwner<T, A>`.
fn generic_args<'a>(ty: &'a Type, expected: &str) -> syn::Result<&'a PathArguments> {
    if let Type::Path(path) = ty
        && let Some(segment) = path.path.segments.last()
        && segment.ident == expected
    {
        return Ok(&segment.arguments);
    }

    Err(syn::Error::new_spanned(
        ty,
        format!("every field must be a `{expected}<T>`"),
    ))
}
