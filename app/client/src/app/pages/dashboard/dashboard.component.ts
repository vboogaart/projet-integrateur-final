import { Component, OnInit } from "@angular/core";
import { AppRoutingModule } from "@app/modules/app-routing.module";
import { LanguageService } from '../../services/language/language.service';
import { AuthService } from "@app/services/authentication/auth.service";
import { __Routes } from "@app/classes/routes";
import { take } from "rxjs";
import { Language } from "@app/classes/language";

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss'],
})
export class DashboardComponent implements OnInit {
  constructor(
    private readonly router: AppRoutingModule,
    private readonly languageService: LanguageService,
    private readonly authService: AuthService,
  ) {
    // TODO link this... this.checkAuthentication();
  }

  FILES = [
    {

    }
  ]

  checkAuthentication() {
    this.authService.isAuthenticated$
      .pipe(take(1))
      .subscribe((isAuthenticated: boolean) => {
        if (!isAuthenticated) {
          this.logout();
        }
      });
  }

  ngOnInit(): void {

  }

  isFrenchLanguage(): boolean {
    return this.languageService.getLanguage() === Language.FR;
  }

  logout(): void {
    // this.authService.logout();
    this.router.navigate(__Routes.HOME);
  }
}
